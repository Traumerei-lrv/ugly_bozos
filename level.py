# level.py
# Reusable gameplay engine for Levels 1 to 5 of "Ugly Bozos".
# Also provides shared player, bullet, power-up, enemy, and HUD helpers reused by boss.py.

import math
import os
import random
import pygame
import settings
import menu
import screens
import sound


# Power-up types that drop randomly when ugly aliens are killed
DROP_TYPES = ["rapid", "spread", "laser", "heavy", "life", "shield"]

# Enemy stats by alien tier (1=Green Lv1 .. 5=Red Lv5)
ENEMY_STATS = {
    1: {
        "hp": 2, "speed": 90.0, "shoots": False, "fire_rate": 0.0,
        "bullet_type": 0, "bullet_speed": 0.0, "shots": 0,
        "score": 100, "color": settings.COLOR_EASY,
    },
    2: {
        "hp": 3, "speed": 80.0, "shoots": True, "fire_rate": 2.4,
        "bullet_type": 0, "bullet_speed": 235.0, "shots": 1,
        "score": 150, "color": settings.COLOR_EASY_PLUS,
    },
    3: {
        "hp": 3, "speed": 136.0, "shoots": True, "fire_rate": 2.0,
        "bullet_type": 1, "bullet_speed": 285.0, "shots": 1,
        "score": 200, "color": settings.COLOR_NORMAL,
    },
    4: {
        "hp": 4, "speed": 96.0, "shoots": True, "fire_rate": 2.15,
        "bullet_type": 1, "bullet_speed": 265.0, "shots": 2,
        "score": 250, "color": settings.COLOR_NORMAL_PLUS,
    },
    5: {
        "hp": 6, "speed": 116.0, "shoots": True, "fire_rate": 1.85,
        "bullet_type": 2, "bullet_speed": 325.0, "shots": 1,
        "score": 350, "color": settings.COLOR_HARDER,
    },
}

# Data table for all 5 progressive levels (one reusable level engine!)
# Earlier enemies remain present in higher levels as a progressive mix.
LEVEL_DATA = {
    1: {
        "label": "LV 1 - EASY",
        "color": settings.COLOR_EASY,
        "timer": settings.LEVEL_TIMERS[1],   # 60s
        "pool": [1],
        "spawn_interval": 2.4,
        "max_alive": 7,
        "obstacles": [],
        "bogs": [],
        "toxic_bogs": False,
    },
    2: {
        "label": "LV 2 - EASY+",
        "color": settings.COLOR_EASY_PLUS,
        "timer": settings.LEVEL_TIMERS[2],   # 70s
        "pool": [1, 2, 2],
        "spawn_interval": 2.15,
        "max_alive": 9,
        "obstacles": [(1, 4), (1, 10), (5, 3), (5, 11)],
        "bogs": [],
        "toxic_bogs": False,
    },
    3: {
        "label": "LV 3 - NORMAL",
        "color": settings.COLOR_NORMAL,
        "timer": settings.LEVEL_TIMERS[3],   # 80s
        "pool": [1, 2, 3, 3],
        "spawn_interval": 1.95,
        "max_alive": 10,
        "obstacles": [(1, 4), (1, 10), (4, 9), (5, 3), (6, 11)],
        "bogs": [(4, 5), (4, 6), (5, 5), (5, 6)],
        "toxic_bogs": False,
    },
    4: {
        "label": "LV 4 - NORMAL+",
        "color": settings.COLOR_NORMAL_PLUS,
        "timer": settings.LEVEL_TIMERS[4],   # 90s
        "pool": [1, 2, 3, 4, 4],
        "spawn_interval": 1.75,
        "max_alive": 12,
        "obstacles": [(1, 4), (1, 10), (5, 3), (5, 11)],
        "bogs": [(2, 6), (2, 7), (5, 6), (5, 7), (4, 2), (4, 12)],
        "toxic_bogs": True,
    },
    5: {
        "label": "LV 5 - HARDER",
        "color": settings.COLOR_HARDER,
        "timer": settings.LEVEL_TIMERS[5],   # 100s
        "pool": [1, 2, 3, 4, 5, 5],
        "spawn_interval": 1.55,
        "max_alive": 13,
        "obstacles": [(1, 4), (1, 10), (4, 9), (5, 3), (6, 11)],
        "bogs": [(4, 5), (4, 6), (5, 5), (5, 6), (2, 11), (6, 2)],
        "toxic_bogs": True,
    },
}


def load_gameplay_assets():
    """Load all gameplay sprites, tiles, bullets, power-ups, and HUD icons ONCE."""
    assets = {}

    # All 3 swamp terrain tilesets (64x64 on screen)
    bayou_path = os.path.join(settings.TILES_DIR, "option_c_bayou_boardwalk_sheet.png")
    marsh_path = os.path.join(settings.TILES_DIR, "option_b_bio_marsh_sheet.png")
    fen_path = os.path.join(settings.TILES_DIR, "option_d_midnight_fen_sheet.png")
    assets["terrains"] = {
        "bayou": menu.load_sheet_row(bayou_path, 32, 32, 0, 6, settings.TILE_SCALE),
        "marsh": menu.load_sheet_row(marsh_path, 32, 32, 0, 6, settings.TILE_SCALE),
        "fen": menu.load_sheet_row(fen_path, 32, 32, 0, 6, settings.TILE_SCALE),
    }

    # All 4 playable character walk and shoot animations (4 directions x 4 frames, 64x64)
    assets["heroes"] = {}
    for hero_key in settings.HERO_KEYS:
        hero_path = os.path.join(settings.SPRITES_DIR, settings.HERO_DATA[hero_key]["sheet"])
        assets["heroes"][hero_key] = {
            "walk": {
                "down":  menu.load_sheet_row(hero_path, 32, 32, 0, 4, 2),
                "up":    menu.load_sheet_row(hero_path, 32, 32, 1, 4, 2),
                "left":  menu.load_sheet_row(hero_path, 32, 32, 2, 4, 2),
                "right": menu.load_sheet_row(hero_path, 32, 32, 3, 4, 2),
            },
            "shoot": {
                "down":  menu.load_sheet_row(hero_path, 32, 32, 4, 4, 2),
                "up":    menu.load_sheet_row(hero_path, 32, 32, 5, 4, 2),
                "left":  menu.load_sheet_row(hero_path, 32, 32, 6, 4, 2),
                "right": menu.load_sheet_row(hero_path, 32, 32, 7, 4, 2),
            },
        }
    assets["stick_walk"] = assets["heroes"]["stickman"]["walk"]
    assets["stick_shoot"] = assets["heroes"]["stickman"]["shoot"]

    # Player B&W bullet variations pre-rotated once for all 4 directions
    bul_path = os.path.join(settings.SPRITES_DIR, "bullets_sheet.png")
    bullet_keys = ["normal", "rapid", "spread", "laser", "heavy"]
    assets["bullets"] = {}
    assets["weapon_icons"] = {}

    for row_i in range(len(bullet_keys)):
        key = bullet_keys[row_i]
        frames_up = menu.load_sheet_row(bul_path, 16, 16, row_i, 4, 2, 0)
        assets["weapon_icons"][key] = frames_up[0]
        if key == "spread" or key == "heavy":
            assets["bullets"][key] = {
                "up": frames_up,
                "down": frames_up,
                "left": frames_up,
                "right": frames_up,
            }
        else:
            assets["bullets"][key] = {
                "up": frames_up,
                "down": menu.load_sheet_row(bul_path, 16, 16, row_i, 4, 2, 180),
                "left": menu.load_sheet_row(bul_path, 16, 16, row_i, 4, 2, 90),
                "right": menu.load_sheet_row(bul_path, 16, 16, row_i, 4, 2, -90),
            }

    # Power-Up pickup animations (32x32)
    pu_path = os.path.join(settings.SPRITES_DIR, "powerups_sheet.png")
    assets["powerups"] = {}
    for row_i in range(len(DROP_TYPES)):
        key = DROP_TYPES[row_i]
        assets["powerups"][key] = menu.load_sheet_row(pu_path, 16, 16, row_i, 4, 2)

    # All 5 ugly alien enemies (move, attack, hit-flash, death pop)
    alien_files = {
        1: "alien_lv1_green_sheet.png",
        2: "alien_lv2_green_sheet.png",
        3: "alien_lv3_yellow_sheet.png",
        4: "alien_lv4_yellow_sheet.png",
        5: "alien_lv5_red_sheet.png",
    }
    assets["enemies"] = {}
    for tier in range(1, 6):
        e_path = os.path.join(settings.SPRITES_DIR, alien_files[tier])
        hurt_row = menu.load_sheet_row(e_path, 32, 32, 2, 4, 2)
        assets["enemies"][tier] = {
            "move": menu.load_sheet_row(e_path, 32, 32, 0, 4, 2),
            "attack": menu.load_sheet_row(e_path, 32, 32, 1, 4, 2),
            "hit_flash": hurt_row[0],
            "death": [hurt_row[2], hurt_row[3]],
        }

    # Enemy projectiles (0=green, 1=yellow, 2=red, 3=purple)
    eb_path = os.path.join(settings.SPRITES_DIR, "enemy_bullets_sheet.png")
    assets["enemy_bullets"] = []
    for row_i in range(4):
        assets["enemy_bullets"].append(menu.load_sheet_row(eb_path, 16, 16, row_i, 4, 2))

    # Purple Boss animations (64x64 x 3 = 192x192)
    boss_path = os.path.join(settings.SPRITES_DIR, "boss_purple_sheet.png")
    boss_hit_row = menu.load_sheet_row(boss_path, 64, 64, 5, 4, 3)
    assets["boss"] = {
        "p1_move": menu.load_sheet_row(boss_path, 64, 64, 0, 4, 3),
        "p1_attack": menu.load_sheet_row(boss_path, 64, 64, 1, 4, 3),
        "p2_move": menu.load_sheet_row(boss_path, 64, 64, 2, 4, 3),
        "p2_attack": menu.load_sheet_row(boss_path, 64, 64, 3, 4, 3),
        "p3_move": menu.load_sheet_row(boss_path, 64, 64, 4, 4, 3),
        "hit_flash": boss_hit_row[0],
        "defeat": [boss_hit_row[1], boss_hit_row[2], boss_hit_row[3]],
    }

    # HUD hearts and subtle glow surfaces created ONCE
    assets["heart_full"] = menu.load_image(os.path.join(settings.UI_DIR, "icon_heart_full.png"), 2, True)
    assets["heart_empty"] = menu.load_image(os.path.join(settings.UI_DIR, "icon_heart_empty.png"), 2, True)

    pu_glow = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.circle(pu_glow, (255, 255, 255, 52), (24, 24), 22)
    assets["pu_glow"] = pu_glow

    pu_glow_shield = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.circle(pu_glow_shield, (108, 238, 255, 72), (24, 24), 23)
    pygame.draw.circle(pu_glow_shield, (220, 252, 255, 110), (24, 24), 19, 2)
    assets["pu_glow_shield"] = pu_glow_shield

    # Protective Shield energy dome sprites built ONCE (88x88 centered on Stickman)
    shield_a = pygame.Surface((88, 88), pygame.SRCALPHA)
    pygame.draw.circle(shield_a, (70, 215, 255, 42), (44, 44), 38)
    pygame.draw.circle(shield_a, (108, 238, 255, 200), (44, 44), 38, 3)
    pygame.draw.circle(shield_a, (235, 252, 255, 210), (44, 44), 35, 1)
    pygame.draw.rect(shield_a, (240, 254, 255, 220), (24, 16, 12, 4))
    pygame.draw.rect(shield_a, (240, 254, 255, 220), (18, 22, 6, 8))
    assets["shield_bubble"] = shield_a

    shield_b = pygame.Surface((88, 88), pygame.SRCALPHA)
    pygame.draw.circle(shield_b, (108, 238, 255, 62), (44, 44), 40)
    pygame.draw.circle(shield_b, (165, 248, 255, 225), (44, 44), 40, 3)
    pygame.draw.circle(shield_b, (255, 255, 255, 220), (44, 44), 37, 1)
    pygame.draw.rect(shield_b, (255, 255, 255, 235), (24, 14, 14, 4))
    pygame.draw.rect(shield_b, (255, 255, 255, 235), (16, 20, 6, 10))
    assets["shield_bubble_pulse"] = shield_b

    shield_hit = pygame.Surface((88, 88), pygame.SRCALPHA)
    pygame.draw.circle(shield_hit, (220, 252, 255, 115), (44, 44), 41)
    pygame.draw.circle(shield_hit, (255, 255, 255, 250), (44, 44), 41, 4)
    assets["shield_bubble_flash"] = shield_hit

    toxic_warn = pygame.Surface((settings.TILE_SIZE, settings.TILE_SIZE), pygame.SRCALPHA)
    toxic_warn.fill((255, 220, 60, 75))
    pygame.draw.rect(toxic_warn, (255, 240, 120, 210), (2, 2, settings.TILE_SIZE - 4, settings.TILE_SIZE - 4), 3)
    assets["toxic_warn"] = toxic_warn

    toxic_active = pygame.Surface((settings.TILE_SIZE, settings.TILE_SIZE), pygame.SRCALPHA)
    toxic_active.fill((190, 255, 70, 120))
    pygame.draw.rect(toxic_active, (255, 95, 95, 230), (2, 2, settings.TILE_SIZE - 4, settings.TILE_SIZE - 4), 3)
    assets["toxic_active"] = toxic_active

    return assets


def create_player(start_x, start_y, hero_key="stickman"):
    """Create the playable character dictionary."""
    player = {
        "hero_key": hero_key,
        "x": float(start_x),
        "y": float(start_y),
        "facing": "right",
        "moving": False,
        "lives": settings.PLAYER_MAX_LIVES,
        "invuln_timer": 0.0,
        "shield_timer": 0.0,
        "shield_flash": 0.0,
        "weapon": "normal",
        "weapon_timer": 0.0,
        "fire_cooldown": 0.0,
        "shoot_anim_timer": 0.0,
        "anim_timer": 0.0,
        "anim_frame": 0,
    }
    return player


def get_player_rect(player):
    """Return the Stickman's tight collision hitbox centered on (x, y)."""
    w = settings.PLAYER_HITBOX_W
    h = settings.PLAYER_HITBOX_H
    return pygame.Rect(int(player["x"] - w // 2), int(player["y"] - h // 2), w, h)


def damage_player(player, sounds=None):
    """Apply 1 heart of damage unless Stickman is shielded or briefly invulnerable."""
    if player["shield_timer"] > 0.0:
        # Shield makes Stickman completely immune to all attacks!
        if player["shield_flash"] <= 0.0:
            player["shield_flash"] = 0.20
            sound.play_sfx(sounds, "shield_block")
        return False

    if player["invuln_timer"] <= 0.0 and player["lives"] > 0:
        player["lives"] = player["lives"] - 1
        player["invuln_timer"] = settings.PLAYER_INVULN_TIME
        sound.play_sfx(sounds, "player_hurt")
        return True
    return False


def update_player(dt, player, obstacles, bog_rects, toxic_active, sounds=None):
    """Update Stickman held-key 4-dir movement, screen limits, obstacles, and timers (Lesson 2)."""
    if player["invuln_timer"] > 0.0:
        player["invuln_timer"] = max(0.0, player["invuln_timer"] - dt)

    if player["shield_timer"] > 0.0:
        player["shield_timer"] = max(0.0, player["shield_timer"] - dt)

    if player["shield_flash"] > 0.0:
        player["shield_flash"] = max(0.0, player["shield_flash"] - dt)

    if player["fire_cooldown"] > 0.0:
        player["fire_cooldown"] = max(0.0, player["fire_cooldown"] - dt)

    if player["shoot_anim_timer"] > 0.0:
        player["shoot_anim_timer"] = max(0.0, player["shoot_anim_timer"] - dt)

    if player["weapon"] != "normal":
        player["weapon_timer"] = player["weapon_timer"] - dt
        if player["weapon_timer"] <= 0.0:
            player["weapon"] = "normal"
            player["weapon_timer"] = 0.0

    # Held keys for smooth 4-directional movement (WASD or Arrow keys)
    keys = pygame.key.get_pressed()
    dx = 0.0
    dy = 0.0

    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        dx = dx - 1.0
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        dx = dx + 1.0
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        dy = dy - 1.0
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        dy = dy + 1.0

    # Update facing direction based on movement input
    if dx < 0:
        player["facing"] = "left"
    elif dx > 0:
        player["facing"] = "right"
    elif dy < 0:
        player["facing"] = "up"
    elif dy > 0:
        player["facing"] = "down"

    # Normalize diagonal movement so diagonals aren't faster
    if dx != 0.0 and dy != 0.0:
        dx = dx * 0.7071
        dy = dy * 0.7071

    player["moving"] = (dx != 0.0 or dy != 0.0)

    # Slow down slightly when wading through swamp bog pools
    speed = settings.PLAYER_SPEED
    p_rect = get_player_rect(player)
    in_bog = False
    for bog in bog_rects:
        if p_rect.colliderect(bog):
            in_bog = True
            break

    if in_bog:
        speed = speed * settings.PLAYER_BOG_MULTIPLIER
        if toxic_active:
            damage_player(player, sounds)

    # Move X first and resolve solid obstacle collisions
    old_x = player["x"]
    player["x"] = player["x"] + dx * speed * dt
    # Screen boundary limits (Lesson 2)
    half_w = settings.PLAYER_HITBOX_W // 2
    if player["x"] < half_w:
        player["x"] = float(half_w)
    elif player["x"] > settings.SCREEN_WIDTH - half_w:
        player["x"] = float(settings.SCREEN_WIDTH - half_w)

    rect_x = get_player_rect(player)
    for obs in obstacles:
        if rect_x.colliderect(obs):
            player["x"] = old_x
            break

    # Move Y next and resolve solid obstacle collisions
    old_y = player["y"]
    player["y"] = player["y"] + dy * speed * dt
    half_h = settings.PLAYER_HITBOX_H // 2
    if player["y"] < settings.ARENA_TOP + half_h:
        player["y"] = float(settings.ARENA_TOP + half_h)
    elif player["y"] > settings.SCREEN_HEIGHT - half_h:
        player["y"] = float(settings.SCREEN_HEIGHT - half_h)

    rect_y = get_player_rect(player)
    for obs in obstacles:
        if rect_y.colliderect(obs):
            player["y"] = old_y
            break

    # Advance Stickman walk/shoot sprite frame using dt
    if player["shoot_anim_timer"] > 0.0:
        progress = 1.0 - (player["shoot_anim_timer"] / settings.SHOOT_ANIM_TIME)
        frame = int(progress * 4)
        if frame > 3:
            frame = 3
        player["anim_frame"] = frame
    elif player["moving"]:
        player["anim_timer"] = player["anim_timer"] + dt
        if player["anim_timer"] >= settings.PLAYER_ANIM_SPEED:
            player["anim_timer"] = player["anim_timer"] - settings.PLAYER_ANIM_SPEED
            player["anim_frame"] = (player["anim_frame"] + 1) % 4
    else:
        player["anim_frame"] = 0
        player["anim_timer"] = 0.0


def fire_player_weapon(player, player_bullets, sounds=None):
    """Fire the Stickman's current B&W bullet variation if cooldown is ready."""
    if player["fire_cooldown"] > 0.0:
        return

    weapon_key = player["weapon"]
    stats = settings.WEAPON_STATS[weapon_key]
    player["fire_cooldown"] = stats["cooldown"]
    player["shoot_anim_timer"] = settings.SHOOT_ANIM_TIME
    sound.play_sfx(sounds, "shoot_" + weapon_key)

    facing = player["facing"]
    dir_x = 0.0
    dir_y = 0.0
    if facing == "up":
        dir_y = -1.0
    elif facing == "down":
        dir_y = 1.0
    elif facing == "left":
        dir_x = -1.0
    else:
        dir_x = 1.0

    # Spawn bullet slightly ahead of the blaster muzzle
    start_x = player["x"] + dir_x * 24.0
    start_y = player["y"] + dir_y * 24.0
    speed = stats["speed"]

    if weapon_key == "spread":
        # 3-way spinning star fan (-18, 0, +18 degrees)
        base_angle = math.atan2(dir_y, dir_x)
        offsets = [-0.31, 0.0, 0.31]
        for off in offsets:
            ang = base_angle + off
            bullet = {
                "x": start_x,
                "y": start_y,
                "vx": math.cos(ang) * speed,
                "vy": math.sin(ang) * speed,
                "kind": weapon_key,
                "dir": facing,
                "damage": stats["damage"],
                "pierce": stats["pierce"],
                "hit_ids": [],
            }
            player_bullets.append(bullet)

    elif weapon_key == "rapid":
        # Fast twin parallel needle darts
        perp_x = -dir_y * 7.0
        perp_y = dir_x * 7.0
        for side in (-1, 1):
            bullet = {
                "x": start_x + perp_x * side,
                "y": start_y + perp_y * side,
                "vx": dir_x * speed,
                "vy": dir_y * speed,
                "kind": weapon_key,
                "dir": facing,
                "damage": stats["damage"],
                "pierce": stats["pierce"],
                "hit_ids": [],
            }
            player_bullets.append(bullet)

    else:
        # Normal, Piercing Laser, or Heavy Mega Orb
        bullet = {
            "x": start_x,
            "y": start_y,
            "vx": dir_x * speed,
            "vy": dir_y * speed,
            "kind": weapon_key,
            "dir": facing,
            "damage": stats["damage"],
            "pierce": stats["pierce"],
            "hit_ids": [],
        }
        player_bullets.append(bullet)


def update_player_bullets(dt, player_bullets, obstacles):
    """Move all player bullets using dt and remove bullets that hit walls/obstacles."""
    kept = []
    for b in player_bullets:
        b["x"] = b["x"] + b["vx"] * dt
        b["y"] = b["y"] + b["vy"] * dt

        if (
            b["x"] < -20
            or b["x"] > settings.SCREEN_WIDTH + 20
            or b["y"] < settings.ARENA_TOP - 20
            or b["y"] > settings.SCREEN_HEIGHT + 20
        ):
            continue

        b_rect = pygame.Rect(int(b["x"] - 8), int(b["y"] - 8), 16, 16)
        hit_obstacle = False
        if not b["pierce"]:
            for obs in obstacles:
                if b_rect.colliderect(obs):
                    hit_obstacle = True
                    break

        if not hit_obstacle:
            kept.append(b)
    return kept


def update_enemy_bullets(dt, enemy_bullets, obstacles, player, sounds=None):
    """Move enemy projectiles using dt and check hits against obstacles and player."""
    p_rect = get_player_rect(player)
    kept = []
    for eb in enemy_bullets:
        eb["x"] = eb["x"] + eb["vx"] * dt
        eb["y"] = eb["y"] + eb["vy"] * dt

        if (
            eb["x"] < -24
            or eb["x"] > settings.SCREEN_WIDTH + 24
            or eb["y"] < settings.ARENA_TOP - 24
            or eb["y"] > settings.SCREEN_HEIGHT + 24
        ):
            continue

        eb_rect = pygame.Rect(int(eb["x"] - 8), int(eb["y"] - 8), 16, 16)
        hit_obs = False
        for obs in obstacles:
            if eb_rect.colliderect(obs):
                hit_obs = True
                break
        if hit_obs:
            continue

        if eb_rect.colliderect(p_rect):
            damage_player(player, sounds)
            continue

        kept.append(eb)
    return kept


def drop_powerup(x, y, powerups):
    """Spawn a random B&W bullet power-up or +1 life badge safely inside the arena."""
    px = max(32.0, min(float(settings.SCREEN_WIDTH - 32), float(x)))
    py = max(float(settings.ARENA_TOP + 32), min(float(settings.SCREEN_HEIGHT - 32), float(y)))
    kind = random.choice(DROP_TYPES)
    item = {
        "x": px,
        "y": py,
        "kind": kind,
        "timer": settings.POWERUP_LIFETIME,
    }
    powerups.append(item)


def update_powerups(dt, powerups, player, sounds=None):
    """Update floating power-ups and apply effects when collected by Stickman."""
    p_rect = get_player_rect(player)
    kept = []
    for item in powerups:
        item["timer"] = item["timer"] - dt
        if item["timer"] <= 0.0:
            continue

        item_rect = pygame.Rect(int(item["x"] - 16), int(item["y"] - 16), 32, 32)
        if p_rect.colliderect(item_rect):
            if item["kind"] == "shield":
                player["shield_timer"] = settings.SHIELD_DURATION
                player["shield_flash"] = 0.18
                sound.play_sfx(sounds, "shield_up")
            elif item["kind"] == "life":
                sound.play_sfx(sounds, "powerup")
                if player["lives"] < settings.PLAYER_MAX_LIVES:
                    player["lives"] = player["lives"] + 1
            else:
                sound.play_sfx(sounds, "powerup")
                player["weapon"] = item["kind"]
                player["weapon_timer"] = settings.POWERUP_DURATION
            continue

        kept.append(item)
    return kept


def build_level_grid(level_num):
    """Build the 15x9 tile grid, solid obstacle rects, and bog pool rects for level_num."""
    cfg = LEVEL_DATA[level_num]
    grid = []
    obstacles = []
    bog_rects = []

    for r in range(9):
        row = []
        for c in range(15):
            if r == 3:
                tile_id = 4  # boardwalk / grate / flagstone lane across middle
            elif (r + c) % 4 == 0:
                tile_id = 1  # moss / reeds detail tile
            else:
                tile_id = 0  # seamless swamp ground
            row.append(tile_id)
        grid.append(row)

    # Place level-specific solid obstacles (cover!)
    for r, c in cfg["obstacles"]:
        grid[r][c] = 5
        obs_rect = pygame.Rect(
            c * settings.TILE_SIZE + 8,
            settings.ARENA_TOP + r * settings.TILE_SIZE + 8,
            settings.TILE_SIZE - 16,
            settings.TILE_SIZE - 16,
        )
        obstacles.append(obs_rect)

    # Place bog slow / toxic hazard pools
    for r, c in cfg["bogs"]:
        if (r + c) % 2 == 0:
            grid[r][c] = 2
        else:
            grid[r][c] = 3
        bog_rect = pygame.Rect(
            c * settings.TILE_SIZE + 6,
            settings.ARENA_TOP + r * settings.TILE_SIZE + 6,
            settings.TILE_SIZE - 12,
            settings.TILE_SIZE - 12,
        )
        bog_rects.append(bog_rect)

    return grid, obstacles, bog_rects


def create_enemy(tier, x, y, enemy_id):
    """Create one ugly alien enemy dictionary."""
    stats = ENEMY_STATS[tier]
    inside_x = (x >= 24 and x <= settings.SCREEN_WIDTH - 24)
    inside_y = (y >= settings.ARENA_TOP + 24 and y <= settings.SCREEN_HEIGHT - 24)
    enemy = {
        "id": enemy_id,
        "tier": tier,
        "x": float(x),
        "y": float(y),
        "entered": (inside_x and inside_y),
        "hp": stats["hp"],
        "max_hp": stats["hp"],
        "speed": stats["speed"],
        "shoots": stats["shoots"],
        "fire_timer": random.uniform(0.9, max(1.2, stats["fire_rate"])),
        "attack_anim": 0.0,
        "hit_flash": 0.0,
        "strafe_dir": random.choice([-1, 1]),
        "strafe_timer": random.uniform(1.0, 2.2),
    }
    return enemy


def pick_random_spawn_pos(player, obstacles):
    """Pick a random entry point just outside the 4 edges of the swamp terrain."""
    edges = ["left", "right", "top", "bottom"]

    for _ in range(20):
        side = random.choice(edges)
        if side == "left":
            rx = -34
            ry = random.randint(settings.ARENA_TOP + 40, settings.SCREEN_HEIGHT - 40)
        elif side == "right":
            rx = settings.SCREEN_WIDTH + 34
            ry = random.randint(settings.ARENA_TOP + 40, settings.SCREEN_HEIGHT - 40)
        elif side == "top":
            rx = random.randint(40, settings.SCREEN_WIDTH - 40)
            ry = settings.ARENA_TOP - 30
        else:
            rx = random.randint(40, settings.SCREEN_WIDTH - 40)
            ry = settings.SCREEN_HEIGHT + 34

        if math.hypot(rx - player["x"], ry - player["y"]) >= 210.0:
            return rx, ry

    # Fallback on the opposite edge from the player
    if player["x"] < settings.SCREEN_WIDTH // 2:
        return settings.SCREEN_WIDTH + 34, settings.ARENA_TOP + settings.ARENA_HEIGHT // 2
    return -34, settings.ARENA_TOP + settings.ARENA_HEIGHT // 2


def create_level_state(level_num, terrain_key, hero_key="stickman"):
    """Initialize a fresh playable level state for Levels 1 to 5."""
    cfg = LEVEL_DATA[level_num]
    grid, obstacles, bog_rects = build_level_grid(level_num)
    player = create_player(160, settings.ARENA_TOP + settings.ARENA_HEIGHT // 2, hero_key)

    state = {
        "level_num": level_num,
        "terrain_key": terrain_key,
        "label": cfg["label"],
        "color": cfg["color"],
        "time_left": float(cfg["timer"]),
        "spawn_timer": 1.1,
        "spawn_interval": cfg["spawn_interval"],
        "max_alive": cfg["max_alive"],
        "pool": cfg["pool"],
        "toxic_bogs": cfg["toxic_bogs"],
        "toxic_cycle": 0.0,
        "toxic_state": "calm",  # "calm", "warn", or "active"
        "grid": grid,
        "obstacles": obstacles,
        "bog_rects": bog_rects,
        "player": player,
        "enemies": [],
        "player_bullets": [],
        "enemy_bullets": [],
        "powerups": [],
        "effects": [],
        "score": 0,
        "next_enemy_id": 1,
        "anim_timer": 0.0,
        "anim_frame": 0,
        "water_timer": 0.0,
        "water_frame": 0,
    }

    # Spawn 3 opening aliens outside the terrain borders so they march right in
    for _ in range(3):
        sx, sy = pick_random_spawn_pos(player, obstacles)
        tier = random.choice(cfg["pool"])
        new_e = create_enemy(tier, sx, sy, state["next_enemy_id"])
        state["next_enemy_id"] = state["next_enemy_id"] + 1
        state["enemies"].append(new_e)

    return state


def update_enemies(dt, enemies, player, obstacles, enemy_bullets, sounds=None):
    """Move all ugly aliens toward/around Stickman and fire ranged attacks."""
    p_rect = get_player_rect(player)

    for e in enemies:
        if e["hit_flash"] > 0.0:
            e["hit_flash"] = max(0.0, e["hit_flash"] - dt)
        if e["attack_anim"] > 0.0:
            e["attack_anim"] = max(0.0, e["attack_anim"] - dt)

        dx = player["x"] - e["x"]
        dy = player["y"] - e["y"]
        dist = math.hypot(dx, dy)
        if dist < 1.0:
            dist = 1.0

        dir_x = dx / dist
        dir_y = dy / dist

        if not e["entered"]:
            # March straight inward from whichever outside border the alien spawned past
            move_x = 0.0
            move_y = 0.0
            if e["x"] < 24:
                move_x = 1.0
            elif e["x"] > settings.SCREEN_WIDTH - 24:
                move_x = -1.0
            if e["y"] < settings.ARENA_TOP + 24:
                move_y = 1.0
            elif e["y"] > settings.SCREEN_HEIGHT - 24:
                move_y = -1.0
        elif e["tier"] == 3 or e["tier"] == 4:
            # Lv3 & Lv4 yellow aliens weave slightly sideways as they close in
            e["strafe_timer"] = e["strafe_timer"] - dt
            if e["strafe_timer"] <= 0.0:
                e["strafe_dir"] = -e["strafe_dir"]
                e["strafe_timer"] = random.uniform(1.0, 2.0)
            move_x = dir_x * 0.78 - dir_y * 0.45 * e["strafe_dir"]
            move_y = dir_y * 0.78 + dir_x * 0.45 * e["strafe_dir"]
        else:
            move_x = dir_x
            move_y = dir_y

        # Move X then Y; let off-screen enemies walk smoothly into the terrain first
        old_x = e["x"]
        e["x"] = e["x"] + move_x * e["speed"] * dt
        if e["entered"]:
            if e["x"] < 24:
                e["x"] = 24.0
            elif e["x"] > settings.SCREEN_WIDTH - 24:
                e["x"] = float(settings.SCREEN_WIDTH - 24)
        e_rect = pygame.Rect(int(e["x"] - 20), int(e["y"] - 20), 40, 40)
        for obs in obstacles:
            if e_rect.colliderect(obs):
                e["x"] = old_x
                break

        old_y = e["y"]
        e["y"] = e["y"] + move_y * e["speed"] * dt
        if e["entered"]:
            if e["y"] < settings.ARENA_TOP + 24:
                e["y"] = float(settings.ARENA_TOP + 24)
            elif e["y"] > settings.SCREEN_HEIGHT - 24:
                e["y"] = float(settings.SCREEN_HEIGHT - 24)
        e_rect = pygame.Rect(int(e["x"] - 20), int(e["y"] - 20), 40, 40)
        for obs in obstacles:
            if e_rect.colliderect(obs):
                e["y"] = old_y
                break

        # Mark enemy as inside once it fully crosses the swamp border
        if not e["entered"]:
            if (
                e["x"] >= 24
                and e["x"] <= settings.SCREEN_WIDTH - 24
                and e["y"] >= settings.ARENA_TOP + 24
                and e["y"] <= settings.SCREEN_HEIGHT - 24
            ):
                e["entered"] = True

        # Contact damage with player
        if e_rect.colliderect(p_rect):
            damage_player(player, sounds)

        # Ranged shooting only once the enemy has entered the visible terrain
        if e["shoots"] and e["entered"]:
            e["fire_timer"] = e["fire_timer"] - dt
            if e["fire_timer"] <= 0.0:
                stats = ENEMY_STATS[e["tier"]]
                e["fire_timer"] = stats["fire_rate"] + random.uniform(-0.25, 0.35)
                e["attack_anim"] = 0.38
                base_ang = math.atan2(dy, dx)
                if stats["shots"] == 2:
                    angles = [base_ang - 0.16, base_ang + 0.16]
                else:
                    angles = [base_ang]
                for ang in angles:
                    enemy_bullets.append({
                        "x": e["x"],
                        "y": e["y"],
                        "vx": math.cos(ang) * stats["bullet_speed"],
                        "vy": math.sin(ang) * stats["bullet_speed"],
                        "kind": stats["bullet_type"],
                    })


def check_bullets_vs_enemies(player_bullets, enemies, powerups, effects, sounds=None):
    """Resolve bullet collisions against aliens, drop power-ups, and return score gained."""
    score_gained = 0
    kept_bullets = []
    any_hit = False

    for b in player_bullets:
        b_rect = pygame.Rect(int(b["x"] - 10), int(b["y"] - 10), 20, 20)
        consumed = False

        for e in enemies:
            if e["hp"] <= 0:
                continue
            if e["id"] in b["hit_ids"]:
                continue

            e_rect = pygame.Rect(int(e["x"] - 22), int(e["y"] - 22), 44, 44)
            if b_rect.colliderect(e_rect):
                e["hp"] = e["hp"] - b["damage"]
                e["hit_flash"] = 0.09
                b["hit_ids"].append(e["id"])
                any_hit = True
                if not b["pierce"]:
                    consumed = True
                    break

        if not consumed:
            kept_bullets.append(b)

    alive_enemies = []
    any_kill = False
    for e in enemies:
        if e["hp"] <= 0:
            any_kill = True
            stats = ENEMY_STATS[e["tier"]]
            score_gained = score_gained + stats["score"]
            effects.append({"x": e["x"], "y": e["y"], "tier": e["tier"], "timer": 0.24})
            if random.random() < settings.POWERUP_DROP_CHANCE:
                drop_powerup(e["x"], e["y"], powerups)
        else:
            alive_enemies.append(e)

    if any_kill:
        sound.play_sfx(sounds, "enemy_die")
    elif any_hit:
        sound.play_sfx(sounds, "enemy_hit")

    return kept_bullets, alive_enemies, score_gained


def update_effects(dt, effects):
    """Advance short enemy death pop effects and remove finished ones."""
    kept = []
    for fx in effects:
        fx["timer"] = fx["timer"] - dt
        if fx["timer"] > 0.0:
            kept.append(fx)
    return kept


def update_level(dt, state, sounds=None):
    """Update one full frame of Level 1-5 gameplay using dt.

    Returns 'game_over', 'level_clear', or None while playing.
    """
    player = state["player"]

    # Animation and water ripple timers
    state["anim_timer"] = state["anim_timer"] + dt
    if state["anim_timer"] >= settings.ALIEN_ANIM_SPEED:
        state["anim_timer"] = state["anim_timer"] - settings.ALIEN_ANIM_SPEED
        state["anim_frame"] = (state["anim_frame"] + 1) % 4

    state["water_timer"] = state["water_timer"] + dt
    if state["water_timer"] >= settings.WATER_ANIM_SPEED:
        state["water_timer"] = state["water_timer"] - settings.WATER_ANIM_SPEED
        state["water_frame"] = (state["water_frame"] + 1) % 2

    # Timed erupting toxic bogs on Levels 4 and 5 (6s cycle)
    if state["toxic_bogs"]:
        state["toxic_cycle"] = (state["toxic_cycle"] + dt) % 6.0
        if state["toxic_cycle"] < 3.4:
            state["toxic_state"] = "calm"
        elif state["toxic_cycle"] < 4.6:
            state["toxic_state"] = "warn"
        else:
            state["toxic_state"] = "active"
    else:
        state["toxic_state"] = "calm"

    # Update player movement and shooting
    is_toxic_now = (state["toxic_state"] == "active")
    update_player(dt, player, state["obstacles"], state["bog_rects"], is_toxic_now, sounds)

    keys = pygame.key.get_pressed()
    if keys[pygame.K_SPACE]:
        fire_player_weapon(player, state["player_bullets"], sounds)

    # Countdown seconds timer; while > 0s, enemies enter from outside the terrain edges!
    if state["time_left"] > 0.0:
        state["time_left"] = state["time_left"] - dt
        if state["time_left"] <= 0.0:
            state["time_left"] = 0.0
            sound.play_sfx(sounds, "clear_all")
        else:
            state["spawn_timer"] = state["spawn_timer"] - dt
            if state["spawn_timer"] <= 0.0 and len(state["enemies"]) < state["max_alive"]:
                state["spawn_timer"] = state["spawn_interval"]
                sx, sy = pick_random_spawn_pos(player, state["obstacles"])
                tier = random.choice(state["pool"])
                new_e = create_enemy(tier, sx, sy, state["next_enemy_id"])
                state["next_enemy_id"] = state["next_enemy_id"] + 1
                state["enemies"].append(new_e)

    # Update bullets, enemies, collisions, power-ups, and death pops
    state["player_bullets"] = update_player_bullets(dt, state["player_bullets"], state["obstacles"])
    update_enemies(dt, state["enemies"], player, state["obstacles"], state["enemy_bullets"], sounds)
    state["enemy_bullets"] = update_enemy_bullets(dt, state["enemy_bullets"], state["obstacles"], player, sounds)

    p_bullets, alive_enemies, gained = check_bullets_vs_enemies(
        state["player_bullets"], state["enemies"], state["powerups"], state["effects"], sounds
    )
    state["player_bullets"] = p_bullets
    state["enemies"] = alive_enemies
    state["score"] = state["score"] + gained

    state["powerups"] = update_powerups(dt, state["powerups"], player, sounds)
    state["effects"] = update_effects(dt, state["effects"])

    # Check Lose condition (lost all lives)
    if player["lives"] <= 0:
        return "game_over"

    # Check Win condition: timer finished AND every last ugly alien is dead!
    if state["time_left"] <= 0.0 and len(state["enemies"]) == 0:
        return "level_clear"

    return None


def draw_arena_tiles(screen, tiles, grid, water_frame, bog_rects, toxic_state, assets):
    """Draw the full 15x9 tiled swamp arena and any active toxic bog telegraph."""
    for r in range(9):
        ty = settings.ARENA_TOP + r * settings.TILE_SIZE
        for c in range(15):
            tx = c * settings.TILE_SIZE
            tile_id = grid[r][c]
            if water_frame == 1:
                if tile_id == 2:
                    tile_id = 3
                elif tile_id == 3:
                    tile_id = 2
            screen.blit(tiles[tile_id], (tx, ty))

    # Draw timed toxic bog warning / eruption overlay on Levels 4-5
    if toxic_state == "warn":
        for bog in bog_rects:
            screen.blit(assets["toxic_warn"], (bog.left - 6, bog.top - 6))
    elif toxic_state == "active":
        for bog in bog_rects:
            screen.blit(assets["toxic_active"], (bog.left - 6, bog.top - 6))


def draw_player(screen, assets, player):
    """Draw the chosen animated hero character and active protective Shield energy dome."""
    skip_body = (player["invuln_timer"] > 0.0 and int(player["invuln_timer"] * 16) % 2 == 0)

    if not skip_body:
        facing = player["facing"]
        frame_i = player["anim_frame"]
        hero_key = player["hero_key"]
        if hero_key in assets["heroes"]:
            hero_art = assets["heroes"][hero_key]
        else:
            hero_art = assets["heroes"]["stickman"]
        if player["shoot_anim_timer"] > 0.0:
            sprite = hero_art["shoot"][facing][frame_i]
        else:
            sprite = hero_art["walk"][facing][frame_i]

        draw_x = int(player["x"] - sprite.get_width() // 2)
        draw_y = int(player["y"] - sprite.get_height() // 2)
        screen.blit(sprite, (draw_x, draw_y))

    # Draw glowing cyan-white Shield bubble + remaining immunity bar when shielded
    if player["shield_timer"] > 0.0:
        show_dome = (player["shield_timer"] >= 2.0) or (int(player["shield_timer"] * 12) % 2 == 0)
        if show_dome:
            if player["shield_flash"] > 0.0:
                dome = assets["shield_bubble_flash"]
            elif int(player["shield_timer"] * 5) % 2 == 0:
                dome = assets["shield_bubble"]
            else:
                dome = assets["shield_bubble_pulse"]
            screen.blit(dome, (int(player["x"] - 44), int(player["y"] - 44)))

        bar_w = 44
        bx = int(player["x"] - bar_w // 2)
        by = int(player["y"] - 48)
        pygame.draw.rect(screen, settings.COLOR_BLACK, (bx, by, bar_w, 6))
        ratio = player["shield_timer"] / settings.SHIELD_DURATION
        fill_w = int((bar_w - 2) * ratio)
        if fill_w > 0:
            pygame.draw.rect(screen, settings.COLOR_SHIELD, (bx + 1, by + 1, fill_w, 4))


def draw_enemy_unit(screen, assets, enemy, anim_frame):
    """Draw one animated ugly alien with white hit-flash and mini pixel HP bar."""
    e_art = assets["enemies"][enemy["tier"]]
    if enemy["hit_flash"] > 0.0:
        sprite = e_art["hit_flash"]
    elif enemy["attack_anim"] > 0.0:
        sprite = e_art["attack"][anim_frame]
    else:
        sprite = e_art["move"][anim_frame]

    draw_x = int(enemy["x"] - sprite.get_width() // 2)
    draw_y = int(enemy["y"] - sprite.get_height() // 2)
    screen.blit(sprite, (draw_x, draw_y))

    # Mini HP bar above multi-HP aliens when damaged or tier >= 2
    if enemy["hp"] < enemy["max_hp"] or enemy["max_hp"] >= 3:
        bar_w = 44
        bx = int(enemy["x"] - bar_w // 2)
        by = draw_y - 8
        pygame.draw.rect(screen, settings.COLOR_BLACK, (bx, by, bar_w, 7))
        fill_w = int((bar_w - 2) * (enemy["hp"] / float(enemy["max_hp"])))
        bar_col = ENEMY_STATS[enemy["tier"]]["color"]
        if fill_w > 0:
            pygame.draw.rect(screen, bar_col, (bx + 1, by + 1, fill_w, 5))


def draw_projectiles_and_powerups(screen, assets, player_bullets, enemy_bullets, powerups, anim_frame):
    """Draw floating B&W power-up badges, B&W player bullets, and colorful enemy shots."""
    for item in powerups:
        # Blink in final 2.5 seconds before disappearing
        if item["timer"] < 2.5 and int(item["timer"] * 10) % 2 == 0:
            continue
        if item["kind"] == "shield":
            screen.blit(assets["pu_glow_shield"], (int(item["x"] - 24), int(item["y"] - 24)))
        else:
            screen.blit(assets["pu_glow"], (int(item["x"] - 24), int(item["y"] - 24)))
        pu_img = assets["powerups"][item["kind"]][anim_frame]
        screen.blit(pu_img, (int(item["x"] - 16), int(item["y"] - 16)))

    for b in player_bullets:
        b_img = assets["bullets"][b["kind"]][b["dir"]][anim_frame]
        screen.blit(b_img, (int(b["x"] - 16), int(b["y"] - 16)))

    for eb in enemy_bullets:
        eb_img = assets["enemy_bullets"][eb["kind"]][anim_frame]
        screen.blit(eb_img, (int(eb["x"] - 16), int(eb["y"] - 16)))


def draw_effects(screen, assets, effects):
    """Draw quick enemy pop/splat animations."""
    for fx in effects:
        death_frames = assets["enemies"][fx["tier"]]["death"]
        if fx["timer"] > 0.12:
            img = death_frames[0]
        else:
            img = death_frames[1]
        screen.blit(img, (int(fx["x"] - 32), int(fx["y"] - 32)))


def draw_hud(
    screen, assets, lives, level_label, level_color, sub_status,
    timer_text, timer_color, weapon_key, weapon_pct, score, shield_active=False
):
    """Draw the crisp 56px pixelated Top HUD Bar matching our approved design."""
    bar_h = settings.HUD_HEIGHT
    pygame.draw.rect(screen, settings.COLOR_HUD_BG, (0, 0, settings.SCREEN_WIDTH, bar_h))
    pygame.draw.line(screen, settings.COLOR_HUD_TOP, (0, 0), (settings.SCREEN_WIDTH, 0), 2)
    pygame.draw.line(screen, settings.COLOR_BLACK, (0, bar_h - 2), (settings.SCREEN_WIDTH, bar_h - 2), 2)
    pygame.draw.line(screen, settings.COLOR_HUD_LINE, (0, bar_h - 4), (settings.SCREEN_WIDTH, bar_h - 4), 2)

    # 1. Lives (B&W pixel hearts — glowing cyan border while Shield immunity is active!)
    if shield_active:
        pygame.draw.rect(screen, (20, 44, 62), (7, 7, 108, 38))
        pygame.draw.rect(screen, settings.COLOR_SHIELD, (7, 7, 108, 38), 2)
    for i in range(settings.PLAYER_MAX_LIVES):
        if i < lives:
            heart_img = assets["heart_full"]
        else:
            heart_img = assets["heart_empty"]
        screen.blit(heart_img, (12 + i * 34, 11))

    pygame.draw.line(screen, settings.COLOR_HUD_LINE, (122, 10), (122, bar_h - 12), 2)

    # 2. Level Badge + Alive / Phase status
    screen.blit(screens.render_pixel_text(level_label, 2, level_color), (134, 8))
    screen.blit(screens.render_pixel_text(sub_status, 2, (215, 226, 248)), (134, 30))

    # 3. Center Prominent Seconds Timer Box (with a smaller lowercase 's' unit)
    t_box = pygame.Rect(354, 6, 196, 42)
    pygame.draw.rect(screen, settings.COLOR_BLACK, t_box)
    pygame.draw.rect(screen, timer_color, t_box, 2)
    pygame.draw.rect(screen, (24, 28, 46), t_box.inflate(-6, -6))

    if timer_text.endswith("s"):
        main_text = timer_text[:-1]
        t_scale = 3
        unit_scale = 2
        main_surf = screens.render_pixel_text(main_text, t_scale, timer_color)
        unit_surf = screens.render_pixel_text("s", unit_scale, timer_color)
        gap = 3
        total_w = main_surf.get_width() + gap + unit_surf.get_width()
        if total_w > t_box.width - 12:
            t_scale = 2
            main_surf = screens.render_pixel_text(main_text, t_scale, timer_color)
            total_w = main_surf.get_width() + gap + unit_surf.get_width()
        start_x = t_box.centerx - total_w // 2
        main_y = t_box.centery - main_surf.get_height() // 2 + 1
        unit_y = main_y + (8 * t_scale) - (8 * unit_scale)
        screen.blit(main_surf, (start_x, main_y))
        screen.blit(unit_surf, (start_x + main_surf.get_width() + gap, unit_y))
    else:
        t_scale = 3
        t_surf = screens.render_pixel_text(timer_text, t_scale, timer_color)
        if t_surf.get_width() > t_box.width - 12:
            t_surf = screens.render_pixel_text(timer_text, 2, timer_color)
        screen.blit(t_surf, t_surf.get_rect(center=(t_box.centerx, t_box.centery + 1)))

    # 4. Active Weapon Icon Box + Power-Up Timer Bar
    w_box = pygame.Rect(566, 8, 38, 38)
    pygame.draw.rect(screen, settings.COLOR_BLACK, w_box)
    pygame.draw.rect(screen, (100, 118, 165), w_box, 2)
    w_icon = assets["weapon_icons"][weapon_key]
    screen.blit(w_icon, w_icon.get_rect(center=w_box.center))

    w_name = settings.WEAPON_STATS[weapon_key]["name"]
    screen.blit(screens.render_pixel_text(w_name, 2, settings.COLOR_WHITE), (612, 8))

    bar_bg = pygame.Rect(612, 30, 108, 12)
    pygame.draw.rect(screen, settings.COLOR_BLACK, bar_bg)
    pygame.draw.rect(screen, (78, 92, 130), bar_bg, 2)
    if weapon_pct > 0.0:
        fill_w = int((bar_bg.width - 4) * weapon_pct)
        pygame.draw.rect(screen, (235, 240, 255), (bar_bg.left + 2, bar_bg.top + 2, fill_w, bar_bg.height - 4))

    pygame.draw.line(screen, settings.COLOR_HUD_LINE, (732, 10), (732, bar_h - 12), 2)

    # 5. Score + Pause Badge
    screen.blit(screens.render_pixel_text("SCORE", 2, (165, 182, 218)), (744, 8))
    score_str = str(score).zfill(4)
    screen.blit(screens.render_pixel_text(score_str, 2, settings.COLOR_WHITE), (744, 30))

    esc_box = pygame.Rect(838, 12, 110, 30)
    pygame.draw.rect(screen, (28, 35, 56), esc_box)
    pygame.draw.rect(screen, (88, 105, 148), esc_box, 2)
    esc_t = screens.render_pixel_text("ESC PAUSE", 2, (210, 222, 248))
    screen.blit(esc_t, esc_t.get_rect(center=esc_box.center))


def draw_level(screen, assets, state):
    """Draw the entire Level 1-5 arena, entities, and HUD."""
    tiles = assets["terrains"][state["terrain_key"]]
    draw_arena_tiles(
        screen, tiles, state["grid"], state["water_frame"],
        state["bog_rects"], state["toxic_state"], assets
    )

    draw_projectiles_and_powerups(
        screen, assets, state["player_bullets"], state["enemy_bullets"],
        state["powerups"], state["anim_frame"]
    )

    for e in state["enemies"]:
        draw_enemy_unit(screen, assets, e, state["anim_frame"])

    draw_effects(screen, assets, state["effects"])
    draw_player(screen, assets, state["player"])

    # Determine seconds timer display & color
    secs = int(math.ceil(state["time_left"]))
    if secs > 0:
        timer_text = "TIME: " + str(secs) + "s"
        if secs <= 10:
            timer_color = settings.COLOR_TIMER_WARN
        else:
            timer_color = settings.COLOR_TIMER_GOLD
    else:
        timer_text = "CLEAR ALL!"
        timer_color = settings.COLOR_TIMER_CLEAR

    sub_status = "ALIVE: " + str(len(state["enemies"]))

    player = state["player"]
    if player["weapon"] == "normal":
        weapon_pct = 1.0
    else:
        weapon_pct = player["weapon_timer"] / settings.POWERUP_DURATION

    draw_hud(
        screen, assets, player["lives"], state["label"], state["color"],
        sub_status, timer_text, timer_color, player["weapon"], weapon_pct, state["score"],
        player["shield_timer"] > 0.0
    )
