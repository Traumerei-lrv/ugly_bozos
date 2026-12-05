# boss.py
# Final Boss Fight ("Overlord Grotesqua") for "Ugly Bozos".
# Unlocks only after Level 5. Features 3 phases, color shift, white hit flash,
# a pygame.draw.rect health bar, mixed alien minions, and a 120-second timer.

import math
import random
import pygame
import settings
import level
import screens
import sound


BOSS_AURA = None


def get_boss_aura():
    """Create one reusable soft purple aura behind Overlord Grotesqua."""
    global BOSS_AURA
    if BOSS_AURA is None:
        BOSS_AURA = pygame.Surface((260, 260), pygame.SRCALPHA)
        pygame.draw.circle(BOSS_AURA, (185, 45, 220, 48), (130, 130), 125)
        pygame.draw.circle(BOSS_AURA, (235, 80, 255, 55), (130, 130), 80)
    return BOSS_AURA


def build_boss_grid():
    """Build the open 15x9 Final Boss arena with corner cover and center floor."""
    grid = []
    obstacles = []
    corner_trees = [(2, 1), (2, 13), (6, 1), (6, 13)]

    for r in range(9):
        row = []
        for c in range(15):
            if (c >= 3 and c <= 11) and (r >= 2 and r <= 6):
                tile_id = 4  # center battle floor (flagstones / boardwalk / grate)
            elif (r == 0 or r == 8) and (c == 0 or c == 1 or c == 13 or c == 14):
                if (r + c) % 2 == 0:
                    tile_id = 2
                else:
                    tile_id = 3
            elif (r, c) in corner_trees:
                tile_id = 5
            elif (r + c) % 3 == 0:
                tile_id = 1
            else:
                tile_id = 0
            row.append(tile_id)
        grid.append(row)

    for r, c in corner_trees:
        obs_rect = pygame.Rect(
            c * settings.TILE_SIZE + 8,
            settings.ARENA_TOP + r * settings.TILE_SIZE + 8,
            settings.TILE_SIZE - 16,
            settings.TILE_SIZE - 16,
        )
        obstacles.append(obs_rect)

    return grid, obstacles


def get_boss_phase(boss):
    """Return Boss phase 1 (100-66%), 2 (66-33%), or 3 (33-0%)."""
    ratio = boss["hp"] / float(boss["max_hp"])
    if ratio > 0.66:
        return 1
    elif ratio > 0.33:
        return 2
    return 3


def create_boss_state(terrain_key, starting_score, hero_key="stickman"):
    """Initialize a fresh 120-second Final Boss Fight state."""
    grid, obstacles = build_boss_grid()
    player = level.create_player(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT - 86, hero_key)
    player["facing"] = "up"

    boss = {
        "x": float(settings.SCREEN_WIDTH // 2),
        "y": 232.0,
        "hp": settings.BOSS_MAX_HP,
        "max_hp": settings.BOSS_MAX_HP,
        "phase": 1,
        "dir_x": 1.0,
        "attack_timer": 1.4,
        "attack_step": 0,
        "attack_anim": 0.0,
        "hit_flash": 0.0,
        "defeating": False,
        "defeat_timer": 0.0,
    }

    state = {
        "terrain_key": terrain_key,
        "time_left": float(settings.LEVEL_TIMERS[6]),  # 120 seconds (2 minutes)
        "grid": grid,
        "obstacles": obstacles,
        "player": player,
        "boss": boss,
        "minions": [],
        "minion_timer": 8.0,
        "powerup_timer": 9.0,
        "player_bullets": [],
        "enemy_bullets": [],
        "powerups": [],
        "effects": [],
        "score": starting_score,
        "next_minion_id": 1000,
        "anim_timer": 0.0,
        "anim_frame": 0,
        "water_timer": 0.0,
        "water_frame": 0,
        "time": 0.0,
        "lose_reason": "ALL LIVES LOST",
    }

    # Drop one early starter power-up on the left so player can test bullet upgrades
    level.drop_powerup(220, 495, state["powerups"])

    return state


def fire_boss_pattern(boss, phase, player, enemy_bullets):
    """Launch readable multi-phase purple void-orb attack patterns."""
    boss["attack_anim"] = 0.45
    bx = boss["x"]
    by = boss["y"] + 34.0
    aim = math.atan2(player["y"] - by, player["x"] - bx)

    if phase == 1:
        # Phase 1: One slow, readable 3-orb downward spread
        offsets = [-0.42, 0.0, 0.42]
        for off in offsets:
            ang = aim + off
            enemy_bullets.append({
                "x": bx, "y": by,
                "vx": math.cos(ang) * 225.0,
                "vy": math.sin(ang) * 225.0,
                "kind": 3,
            })

    elif phase == 2:
        # Phase 2: Alternates 5-orb spread and faster aimed 3-orb burst
        if boss["attack_step"] % 2 == 0:
            offsets = [-0.62, -0.31, 0.0, 0.31, 0.62]
            speed = 250.0
        else:
            offsets = [-0.18, 0.0, 0.18]
            speed = 310.0

        for off in offsets:
            ang = aim + off
            enemy_bullets.append({
                "x": bx, "y": by,
                "vx": math.cos(ang) * speed,
                "vy": math.sin(ang) * speed,
                "kind": 3,
            })

    else:
        # Phase 3: Combined aimed burst + radial 8-way void ring!
        for off in (-0.22, 0.0, 0.22):
            ang = aim + off
            enemy_bullets.append({
                "x": bx, "y": by,
                "vx": math.cos(ang) * 320.0,
                "vy": math.sin(ang) * 320.0,
                "kind": 3,
            })

        if boss["attack_step"] % 2 == 1:
            for k in range(8):
                ang = k * (math.pi / 4.0) + 0.2
                enemy_bullets.append({
                    "x": bx, "y": by,
                    "vx": math.cos(ang) * 230.0,
                    "vy": math.sin(ang) * 230.0,
                    "kind": 3,
                })

    boss["attack_step"] = boss["attack_step"] + 1


def check_bullets_vs_boss(player_bullets, boss, sounds=None):
    """Check player bullets hitting Overlord Grotesqua and trigger white hit flash."""
    boss_rect = pygame.Rect(int(boss["x"] - 64), int(boss["y"] - 64), 128, 128)
    kept = []
    boss_hit = False

    for b in player_bullets:
        b_rect = pygame.Rect(int(b["x"] - 10), int(b["y"] - 10), 20, 20)
        if b_rect.colliderect(boss_rect) and (-99 not in b["hit_ids"]):
            boss["hp"] = boss["hp"] - b["damage"]
            if boss["hp"] < 0:
                boss["hp"] = 0
            boss["hit_flash"] = 0.09  # White hit flash (Slide 9!)
            boss_hit = True
            b["hit_ids"].append(-99)
            if b["pierce"]:
                kept.append(b)
        else:
            kept.append(b)

    if boss_hit:
        sound.play_sfx(sounds, "enemy_hit")

    return kept


def update_boss_fight(dt, state, sounds=None):
    """Update one frame of the 120s 3-Phase Boss Fight using dt.

    Returns 'victory', 'game_over', or None while fighting.
    """
    boss = state["boss"]
    player = state["player"]
    state["time"] = state["time"] + dt

    # Sprite and water timers
    state["anim_timer"] = state["anim_timer"] + dt
    if state["anim_timer"] >= settings.ALIEN_ANIM_SPEED:
        state["anim_timer"] = state["anim_timer"] - settings.ALIEN_ANIM_SPEED
        state["anim_frame"] = (state["anim_frame"] + 1) % 4

    state["water_timer"] = state["water_timer"] + dt
    if state["water_timer"] >= settings.WATER_ANIM_SPEED:
        state["water_timer"] = state["water_timer"] - settings.WATER_ANIM_SPEED
        state["water_frame"] = (state["water_frame"] + 1) % 2

    # Play boss shattering explosion animation before Victory screen
    if boss["defeating"]:
        boss["defeat_timer"] = boss["defeat_timer"] - dt
        if boss["defeat_timer"] <= 0.0:
            return "victory"
        return None

    # 120-second Boss countdown timer
    state["time_left"] = state["time_left"] - dt
    if state["time_left"] <= 0.0:
        state["time_left"] = 0.0
        state["lose_reason"] = "TIME RAN OUT!"
        return "game_over"

    # Update player movement and shooting (reusing level.py functions!)
    level.update_player(dt, player, state["obstacles"], [], False, sounds)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_SPACE]:
        level.fire_player_weapon(player, state["player_bullets"], sounds)

    # Determine Boss phase (1, 2, or 3) and speed/attack cadence
    phase = get_boss_phase(boss)
    if phase > boss["phase"]:
        boss["phase"] = phase
        sound.play_sfx(sounds, "boss_phase")
    if phase == 1:
        boss_speed = settings.BOSS_SPEED_P1
        attack_gap = 1.85
    elif phase == 2:
        boss_speed = settings.BOSS_SPEED_P2
        attack_gap = 1.35
    else:
        boss_speed = settings.BOSS_SPEED_P3
        attack_gap = 1.05

    # Boss horizontal sweep + subtle bobbing
    if boss["hit_flash"] > 0.0:
        boss["hit_flash"] = max(0.0, boss["hit_flash"] - dt)
    if boss["attack_anim"] > 0.0:
        boss["attack_anim"] = max(0.0, boss["attack_anim"] - dt)

    boss["x"] = boss["x"] + boss["dir_x"] * boss_speed * dt
    if boss["x"] < 170.0:
        boss["x"] = 170.0
        boss["dir_x"] = 1.0
    elif boss["x"] > settings.SCREEN_WIDTH - 170.0:
        boss["x"] = float(settings.SCREEN_WIDTH - 170)
        boss["dir_x"] = -1.0
    boss["y"] = 228.0 + math.sin(state["time"] * (1.8 + phase * 0.5)) * 16.0

    # Boss attacks
    boss["attack_timer"] = boss["attack_timer"] - dt
    if boss["attack_timer"] <= 0.0:
        boss["attack_timer"] = attack_gap
        fire_boss_pattern(boss, phase, player, state["enemy_bullets"])

    # Boss contact damage if player walks directly into the boss
    p_rect = level.get_player_rect(player)
    boss_body = pygame.Rect(int(boss["x"] - 56), int(boss["y"] - 56), 112, 112)
    if p_rect.colliderect(boss_body):
        level.damage_player(player, sounds)

    # Occasional mixed ugly alien helpers in Phase 2 & 3 (max 2 alive)
    if phase >= 2:
        state["minion_timer"] = state["minion_timer"] - dt
        if state["minion_timer"] <= 0.0 and len(state["minions"]) < 2:
            state["minion_timer"] = 9.0
            sx, sy = level.pick_random_spawn_pos(player, state["obstacles"])
            tier = random.choice([1, 2, 3])
            m = level.create_enemy(tier, sx, sy, state["next_minion_id"])
            state["next_minion_id"] = state["next_minion_id"] + 1
            state["minions"].append(m)

    # Periodic B&W power-up supply drop so boss fight stays energetic and beatable
    state["powerup_timer"] = state["powerup_timer"] - dt
    if state["powerup_timer"] <= 0.0 and len(state["powerups"]) < 2:
        state["powerup_timer"] = 10.5
        px = random.randint(180, settings.SCREEN_WIDTH - 180)
        py = random.randint(360, settings.SCREEN_HEIGHT - 64)
        level.drop_powerup(px, py, state["powerups"])

    # Update bullets, minions, collisions, power-ups, and effects (reused!)
    state["player_bullets"] = level.update_player_bullets(dt, state["player_bullets"], state["obstacles"])
    state["player_bullets"] = check_bullets_vs_boss(state["player_bullets"], boss, sounds)

    level.update_enemies(dt, state["minions"], player, state["obstacles"], state["enemy_bullets"], sounds)
    state["enemy_bullets"] = level.update_enemy_bullets(dt, state["enemy_bullets"], state["obstacles"], player, sounds)

    p_bul, alive_m, gained = level.check_bullets_vs_enemies(
        state["player_bullets"], state["minions"], state["powerups"], state["effects"], sounds
    )
    state["player_bullets"] = p_bul
    state["minions"] = alive_m
    state["score"] = state["score"] + gained

    state["powerups"] = level.update_powerups(dt, state["powerups"], player, sounds)
    state["effects"] = level.update_effects(dt, state["effects"])

    # Check if Boss was defeated!
    if boss["hp"] <= 0:
        boss["defeating"] = True
        boss["defeat_timer"] = 0.9
        state["score"] = state["score"] + 1500
        state["enemy_bullets"] = []
        state["minions"] = []
        sound.stop_music()
        sound.play_sfx(sounds, "boss_defeat")
        return None

    # Check if player lost all lives
    if player["lives"] <= 0:
        state["lose_reason"] = "ALL LIVES LOST"
        return "game_over"

    return None


def draw_boss_health_bar(screen, boss):
    """Draw the prominent Slide 9 Boss Health Bar using pygame.draw.rect + phase notches."""
    phase = get_boss_phase(boss)
    hb_panel = pygame.Rect(190, 66, 580, 48)
    pygame.draw.rect(screen, (14, 10, 26), hb_panel)

    if phase == 1:
        border_col = (180, 110, 255)
        fill_col = (145, 46, 217)
        hi_col = (210, 125, 255)
        title_col = (220, 175, 255)
    elif phase == 2:
        border_col = (235, 105, 225)
        fill_col = (225, 45, 190)
        hi_col = (255, 145, 240)
        title_col = (255, 165, 245)
    else:
        border_col = (255, 95, 130)
        fill_col = (225, 36, 78)
        hi_col = (255, 145, 165)
        title_col = (255, 145, 165)

    pygame.draw.rect(screen, border_col, hb_panel, 2)

    lbl = screens.render_pixel_text("OVERLORD GROTESQUA - PHASE " + str(phase), 2, title_col)
    screen.blit(lbl, lbl.get_rect(centerx=settings.SCREEN_WIDTH // 2, top=72))

    bar_rect = pygame.Rect(212, 92, 536, 14)
    pygame.draw.rect(screen, (28, 16, 40), bar_rect)

    ratio = boss["hp"] / float(boss["max_hp"])
    fill_w = int((bar_rect.width - 4) * ratio)
    if fill_w > 0:
        pygame.draw.rect(screen, fill_col, (bar_rect.left + 2, bar_rect.top + 2, fill_w, bar_rect.height - 4))
        pygame.draw.rect(screen, hi_col, (bar_rect.left + 2, bar_rect.top + 2, fill_w, 3))

    # 33% and 66% phase divider notches
    for frac in (0.33, 0.66):
        nx = bar_rect.left + int(bar_rect.width * frac)
        pygame.draw.line(screen, (14, 10, 26), (nx, bar_rect.top), (nx, bar_rect.bottom - 1), 2)

    pygame.draw.rect(screen, (230, 215, 255), bar_rect, 2)


def draw_boss_sprite(screen, assets, boss, anim_frame):
    """Draw Overlord Grotesqua with phase color shift, white hit flash, or defeat burst."""
    b_art = assets["boss"]
    if boss["defeating"]:
        if boss["defeat_timer"] > 0.6:
            sprite = b_art["defeat"][0]
        elif boss["defeat_timer"] > 0.3:
            sprite = b_art["defeat"][1]
        else:
            sprite = b_art["defeat"][2]
    elif boss["hit_flash"] > 0.0:
        # Slide 9: boss flashes white when hit!
        sprite = b_art["hit_flash"]
    else:
        phase = get_boss_phase(boss)
        if phase == 1:
            if boss["attack_anim"] > 0.0:
                sprite = b_art["p1_attack"][anim_frame]
            else:
                sprite = b_art["p1_move"][anim_frame]
        elif phase == 2:
            if boss["attack_anim"] > 0.0:
                sprite = b_art["p2_attack"][anim_frame]
            else:
                sprite = b_art["p2_move"][anim_frame]
        else:
            sprite = b_art["p3_move"][anim_frame]

    # Soft cosmic purple aura behind the Boss
    aura = get_boss_aura()
    screen.blit(aura, (int(boss["x"] - 130), int(boss["y"] - 130)))
    screen.blit(sprite, (int(boss["x"] - 96), int(boss["y"] - 96)))


def draw_boss_fight(screen, assets, state):
    """Draw the complete Final Boss Fight arena, Boss, entities, HP bar, and 120s HUD."""
    tiles = assets["terrains"][state["terrain_key"]]
    level.draw_arena_tiles(screen, tiles, state["grid"], state["water_frame"], [], "calm", assets)

    draw_boss_sprite(screen, assets, state["boss"], state["anim_frame"])

    level.draw_projectiles_and_powerups(
        screen, assets, state["player_bullets"], state["enemy_bullets"],
        state["powerups"], state["anim_frame"]
    )

    for m in state["minions"]:
        level.draw_enemy_unit(screen, assets, m, state["anim_frame"])

    level.draw_effects(screen, assets, state["effects"])
    level.draw_player(screen, assets, state["player"])

    draw_boss_health_bar(screen, state["boss"])

    # 120s countdown timer in top HUD bar
    secs = int(math.ceil(state["time_left"]))
    timer_text = "TIME: " + str(secs) + "s"
    if secs <= 15:
        timer_color = settings.COLOR_TIMER_WARN
    else:
        timer_color = (235, 165, 255)

    phase = get_boss_phase(state["boss"])
    player = state["player"]
    if player["weapon"] == "normal":
        weapon_pct = 1.0
    else:
        weapon_pct = player["weapon_timer"] / settings.POWERUP_DURATION

    level.draw_hud(
        screen, assets, player["lives"], "FINAL BOSS", settings.COLOR_BOSS,
        "PHASE " + str(phase) + " / 3", timer_text, timer_color,
        player["weapon"], weapon_pct, state["score"], player["shield_timer"] > 0.0
    )
