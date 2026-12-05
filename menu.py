# menu.py
# Landing page (Main Menu), Controls screen, and Terrain Selection screen for "Ugly Bozos".
# Uses Lesson 1 drawing, Lesson 2 keyboard/mouse controls + dt,
# and Lesson 3 os.path asset loading, tiling, rotate/flip, and sprite sheet animation.

import math
import os
import pygame
import settings
import screens
import sound


# Firefly starting positions on the Landing Page (x, y, phase offset)
FIREFLY_POINTS = [
    (256, 112, 0.0),
    (344, 184, 1.1),
    (636, 152, 2.2),
    (724, 100, 3.0),
    (168, 280, 0.7),
    (808, 272, 1.9),
    (308, 360, 2.8),
    (668, 384, 3.7),
    (140, 520, 1.4),
    (836, 536, 2.5),
]

# Firefly positions on the Controls screen
CONTROLS_FIREFLIES = [
    (72, 74, 0.2),
    (162, 48, 1.4),
    (802, 54, 2.3),
    (900, 86, 3.1),
    (44, 526, 0.9),
    (912, 518, 2.0),
]

# Firefly positions on the Terrain Selection screen
TERRAIN_FIREFLIES = [
    (68, 84, 0.3),
    (116, 48, 1.5),
    (836, 56, 2.4),
    (904, 92, 3.2),
    (48, 520, 0.8),
    (916, 512, 2.1),
]

# Dead swamp tree tile positions (row, col)
DEAD_TREE_TILES = [(5, 1), (5, 13), (8, 2), (8, 12)]
CONTROLS_TREE_TILES = [(4, 0), (4, 14), (8, 0), (8, 14)]
TERRAIN_TREE_TILES = [(3, 0), (3, 14), (8, 0), (8, 14)]

# 4x3 mini-arena map used inside each Terrain Selection preview window
TERRAIN_MINI_MAP = [
    [2, 1, 0, 5],
    [4, 4, 4, 4],
    [0, 5, 1, 3],
]

# Ordered terrain keys and display names
TERRAIN_KEYS = ["bayou", "marsh", "fen"]
TERRAIN_LABELS = {
    "bayou": "SUNKEN BAYOU",
    "marsh": "TOXIC MARSH",
    "fen": "MIDNIGHT FEN",
}

# Required Level Lock Rule (PDF Slide 11)
# Level 1 starts unlocked; Levels 2 to 5 and the Final Boss start locked.
unlocked = [True, False, False, False, False]
boss_unlocked = False


def finish_level(n):
    """Unlock the next level after finishing level n (1 to 5)."""
    global boss_unlocked
    if n < 5:
        unlocked[n] = True       # open next level
    else:
        boss_unlocked = True     # boss opens only after Level 5


def can_select(n):
    """Return True if level n (1..5) or boss (6) is unlocked."""
    if n == 6:
        return boss_unlocked
    return unlocked[n - 1]       # False = locked


def load_image(file_path, scale, use_alpha):
    """Load one image once, convert it properly, and scale with crisp pixels."""
    if use_alpha:
        image = pygame.image.load(file_path).convert_alpha()
    else:
        image = pygame.image.load(file_path).convert()

    if scale != 1:
        new_w = image.get_width() * scale
        new_h = image.get_height() * scale
        image = pygame.transform.scale(image, (new_w, new_h))
    return image


def load_sheet_row(file_path, frame_w, frame_h, row, count, scale, rotate_deg=0):
    """Slice one horizontal row of animation frames from a sprite sheet."""
    sheet = pygame.image.load(file_path).convert_alpha()
    frames = []
    for col in range(count):
        crop_rect = pygame.Rect(col * frame_w, row * frame_h, frame_w, frame_h)
        frame = sheet.subsurface(crop_rect).copy()
        if scale != 1:
            frame = pygame.transform.scale(frame, (frame_w * scale, frame_h * scale))
        if rotate_deg != 0:
            frame = pygame.transform.rotate(frame, rotate_deg)
        frames.append(frame)
    return frames


def make_shadow_surface(width, height, alpha):
    """Create one reusable translucent dark drop shadow surface."""
    shadow = pygame.Surface((width, height), pygame.SRCALPHA)
    shadow.fill((settings.COLOR_SHADOW[0], settings.COLOR_SHADOW[1], settings.COLOR_SHADOW[2], alpha))
    return shadow


def build_hero_stage_surface(tiles, width, height, selected):
    """Pre-build one mini swamp boardwalk stage portrait background (Lesson 3)."""
    stage = pygame.Surface((width, height))
    for r in range(4):
        for c in range(5):
            tx = c * settings.TILE_SIZE - 16
            ty = r * settings.TILE_SIZE - 18
            if r == 2:
                tile = tiles[4]
            elif (r + c) % 3 == 0:
                tile = tiles[1]
            else:
                tile = tiles[0]
            stage.blit(tile, (tx, ty))

    if not selected:
        dim = pygame.Surface((width, height), pygame.SRCALPHA)
        dim.fill((12, 16, 28, 105))
        stage.blit(dim, (0, 0))
    else:
        glow = pygame.Surface((width, height), pygame.SRCALPHA)
        r_max = int(min(width, height) * 0.44)
        pygame.draw.circle(glow, (206, 152, 255, 22), (width // 2, height // 2), r_max)
        pygame.draw.circle(glow, (235, 210, 255, 22), (width // 2, height // 2), int(r_max * 0.68))
        stage.blit(glow, (0, 0))

    border_col = (180, 140, 230) if selected else (18, 22, 36)
    pygame.draw.rect(stage, border_col, (0, 0, width, height), 2)
    return stage.convert()


def build_hero_card_surface(width, height, selected):
    """Pre-build the crisp Design 1 card frame + SELECT pill once before the loop."""
    card = pygame.Surface((width, height))
    rect = pygame.Rect(0, 0, width, height)

    if selected:
        pygame.draw.rect(card, (24, 24, 46), rect)
        pygame.draw.rect(card, (206, 148, 255), rect, 4)
        pygame.draw.rect(card, (255, 255, 255), rect.inflate(-4, -4), 2)
    else:
        pygame.draw.rect(card, (28, 34, 52), rect)
        pygame.draw.rect(card, (66, 76, 104), rect, 2)
        pygame.draw.rect(card, (16, 20, 34), rect.inflate(-4, -4), 2)

    pill = pygame.Rect(18, height - 50, width - 36, 36)
    if selected:
        pygame.draw.rect(card, (252, 250, 255), pill)
        pygame.draw.rect(card, (192, 138, 255), pill, 3)
        pygame.draw.rect(card, (226, 212, 255), pill.inflate(-6, -6), 1)
        lbl = screens.render_pixel_text("SELECT", 2, (24, 22, 46), (220, 212, 245))
        tx = pill.centerx - lbl.get_width() // 2 + 6
        ty = pill.centery - lbl.get_height() // 2
        px = tx - 14
        py = pill.centery
        pygame.draw.polygon(card, (24, 22, 46), [(px, py - 6), (px, py + 6), (px + 7, py)])
        card.blit(lbl, (tx, ty))
    else:
        pygame.draw.rect(card, (44, 52, 74), pill)
        pygame.draw.rect(card, (78, 90, 122), pill, 2)
        pygame.draw.line(card, (26, 30, 46), (pill.left + 2, pill.bottom - 2), (pill.right - 2, pill.bottom - 2), 2)
        lbl = screens.render_pixel_text("SELECT", 2, (212, 222, 242), (18, 22, 36))
        card.blit(lbl, (pill.centerx - lbl.get_width() // 2, pill.centery - lbl.get_height() // 2))

    return card.convert()


def build_terrain_preview_frames(tiles):
    """Pre-build 2 rippling 240x174 mini-map preview surfaces for one terrain."""
    preview_w = 240
    preview_h = 174
    offset_x = -(4 * settings.TILE_SIZE - preview_w) // 2
    offset_y = -(3 * settings.TILE_SIZE - preview_h) // 2

    frames = []
    for water_frame in range(2):
        full_map = pygame.Surface((4 * settings.TILE_SIZE, 3 * settings.TILE_SIZE))
        for r in range(3):
            for c in range(4):
                tile_id = TERRAIN_MINI_MAP[r][c]
                if water_frame == 1:
                    if tile_id == 2:
                        tile_id = 3
                    elif tile_id == 3:
                        tile_id = 2
                full_map.blit(tiles[tile_id], (c * settings.TILE_SIZE, r * settings.TILE_SIZE))

        cropped = pygame.Surface((preview_w, preview_h)).convert()
        cropped.blit(full_map, (offset_x, offset_y))
        frames.append(cropped)
    return frames


def load_landing_assets():
    """Load all Landing Page, Controls, and Terrain Selection assets ONCE before the loop."""
    assets = {}

    # Background sky and all 3 swamp terrain tilesets
    assets["sky"] = load_image(os.path.join(settings.UI_DIR, "landing_sky.png"), 4, True)
    assets["terrain_sky"] = load_image(os.path.join(settings.UI_DIR, "terrain_sky.png"), 4, True)

    bayou_path = os.path.join(settings.TILES_DIR, "option_c_bayou_boardwalk_sheet.png")
    marsh_path = os.path.join(settings.TILES_DIR, "option_b_bio_marsh_sheet.png")
    fen_path = os.path.join(settings.TILES_DIR, "option_d_midnight_fen_sheet.png")

    assets["tiles_bayou"] = load_sheet_row(bayou_path, 32, 32, 0, 6, settings.TILE_SCALE)
    assets["tiles_marsh"] = load_sheet_row(marsh_path, 32, 32, 0, 6, settings.TILE_SCALE)
    assets["tiles_fen"] = load_sheet_row(fen_path, 32, 32, 0, 6, settings.TILE_SCALE)

    # Animated ugly alien enemies and purple boss for Landing Page (3x)
    boss_path = os.path.join(settings.SPRITES_DIR, "boss_purple_sheet.png")
    lv1_path = os.path.join(settings.SPRITES_DIR, "alien_lv1_green_sheet.png")
    lv2_path = os.path.join(settings.SPRITES_DIR, "alien_lv2_green_sheet.png")
    lv3_path = os.path.join(settings.SPRITES_DIR, "alien_lv3_yellow_sheet.png")
    lv5_path = os.path.join(settings.SPRITES_DIR, "alien_lv5_red_sheet.png")

    assets["boss_frames"] = load_sheet_row(boss_path, 64, 64, 0, 4, 3)
    assets["alien_lv1_frames"] = load_sheet_row(lv1_path, 32, 32, 0, 4, 3)
    assets["alien_lv2_frames"] = load_sheet_row(lv2_path, 32, 32, 0, 4, 3)
    assets["alien_lv3_frames"] = load_sheet_row(lv3_path, 32, 32, 0, 4, 3)
    assets["alien_lv5_frames"] = load_sheet_row(lv5_path, 32, 32, 0, 4, 3)

    # Minecraft-style blocky title, tagline, and pixelated menu panel
    assets["title_logo"] = load_image(os.path.join(settings.UI_DIR, "title_logo.png"), 7, True)
    assets["title_tagline"] = load_image(os.path.join(settings.UI_DIR, "title_tagline.png"), 2, True)
    assets["panel_box"] = load_image(os.path.join(settings.UI_DIR, "panel_box.png"), 3, True)
    assets["panel_shadow"] = make_shadow_surface(
        assets["panel_box"].get_width(),
        assets["panel_box"].get_height(),
        165,
    )

    # Strictly two pixelated buttons on Landing Page: PLAY and CONTROLS
    assets["btn_play_selected"] = load_image(os.path.join(settings.UI_DIR, "btn_play_selected.png"), 1, True)
    assets["btn_play_normal"] = load_image(os.path.join(settings.UI_DIR, "btn_play_normal.png"), 1, True)
    assets["btn_controls_selected"] = load_image(os.path.join(settings.UI_DIR, "btn_controls_selected.png"), 1, True)
    assets["btn_controls_normal"] = load_image(os.path.join(settings.UI_DIR, "btn_controls_normal.png"), 1, True)

    # Pixel selector arrows (flip right arrow horizontally for the left-pointing one)
    arrow_right = load_image(os.path.join(settings.UI_DIR, "selector_arrow.png"), 3, True)
    arrow_left = pygame.transform.flip(arrow_right, True, False)
    assets["arrow_right"] = arrow_right
    assets["arrow_left"] = arrow_left

    # ---------------- CONTROLS SCREEN ASSETS ----------------
    assets["title_controls"] = load_image(os.path.join(settings.UI_DIR, "title_controls.png"), 6, True)
    assets["controls_left_panel"] = load_image(os.path.join(settings.UI_DIR, "controls_left_panel.png"), 1, True)
    assets["controls_right_panel"] = load_image(os.path.join(settings.UI_DIR, "controls_right_panel.png"), 1, True)
    assets["controls_panel_shadow"] = make_shadow_surface(
        assets["controls_left_panel"].get_width(),
        assets["controls_left_panel"].get_height(),
        175,
    )

    scrim_controls = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SRCALPHA)
    scrim_controls.fill((8, 10, 22, 130))
    assets["controls_scrim"] = scrim_controls

    # Shared pixelated < BACK buttons (selected + normal) and drop shadow
    assets["btn_back_selected"] = load_image(os.path.join(settings.UI_DIR, "btn_back_selected.png"), 1, True)
    assets["btn_back_normal"] = load_image(os.path.join(settings.UI_DIR, "btn_back_normal.png"), 1, True)
    assets["btn_back_shadow"] = make_shadow_surface(
        assets["btn_back_selected"].get_width(),
        assets["btn_back_selected"].get_height(),
        170,
    )

    # Live animated Stickman, Bullets, Power-Ups, and Difficulty Aliens for Controls screen
    stick_path = os.path.join(settings.SPRITES_DIR, "stickman_sheet.png")
    bullets_path = os.path.join(settings.SPRITES_DIR, "bullets_sheet.png")
    powerups_path = os.path.join(settings.SPRITES_DIR, "powerups_sheet.png")

    assets["ctrl_stick_walk"] = load_sheet_row(stick_path, 32, 32, 0, 4, 2)
    assets["ctrl_stick_shoot"] = load_sheet_row(stick_path, 32, 32, 7, 4, 2)
    assets["ctrl_bullet_normal"] = load_sheet_row(bullets_path, 16, 16, 0, 4, 2, -90)

    powerup_rows = []
    for row_index in range(6):
        powerup_rows.append(load_sheet_row(powerups_path, 16, 16, row_index, 4, 2))
    assets["ctrl_powerups"] = powerup_rows

    assets["ctrl_bullets"] = [
        load_sheet_row(bullets_path, 16, 16, 1, 4, 2, -90),  # rapid twin darts
        load_sheet_row(bullets_path, 16, 16, 2, 4, 2, 0),    # spinning spread star
        load_sheet_row(bullets_path, 16, 16, 3, 4, 2, -90),  # piercing laser bolt
        load_sheet_row(bullets_path, 16, 16, 4, 4, 2, 0),    # heavy mega orb
    ]

    assets["ctrl_enemies"] = [
        load_sheet_row(lv1_path, 32, 32, 0, 4, 2),   # Easy (Green)
        load_sheet_row(lv3_path, 32, 32, 0, 4, 2),   # Normal (Yellow)
        load_sheet_row(lv5_path, 32, 32, 0, 4, 2),   # Hard (Red)
        load_sheet_row(boss_path, 64, 64, 0, 4, 1),  # Boss (Purple, exact 1x = 64x64)
    ]

    # ---------------- TERRAIN SELECTION ASSETS ----------------
    assets["title_terrain"] = load_image(os.path.join(settings.UI_DIR, "title_terrain.png"), 6, True)
    assets["terrain_pointer"] = load_image(os.path.join(settings.UI_DIR, "terrain_pointer.png"), 1, True)

    scrim_terrain = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SRCALPHA)
    scrim_terrain.fill((8, 10, 20, 105))
    assets["terrain_scrim"] = scrim_terrain

    cards_selected = []
    cards_normal = []
    for key in TERRAIN_KEYS:
        sel_file = os.path.join(settings.UI_DIR, "terrain_card_" + key + "_selected.png")
        norm_file = os.path.join(settings.UI_DIR, "terrain_card_" + key + "_normal.png")
        cards_selected.append(load_image(sel_file, 1, True))
        cards_normal.append(load_image(norm_file, 1, True))

    assets["terrain_cards_selected"] = cards_selected
    assets["terrain_cards_normal"] = cards_normal
    assets["terrain_card_shadow"] = make_shadow_surface(
        cards_selected[0].get_width(),
        cards_selected[0].get_height(),
        175,
    )

    # Pre-built rippling mini-map previews for Sunken Bayou, Toxic Marsh, and Midnight Fen
    assets["terrain_previews"] = [
        build_terrain_preview_frames(assets["tiles_bayou"]),
        build_terrain_preview_frames(assets["tiles_marsh"]),
        build_terrain_preview_frames(assets["tiles_fen"]),
    ]

    # ---------------- LEVEL / DIFFICULTY SELECTION ASSETS ----------------
    assets["title_levels"] = load_image(os.path.join(settings.UI_DIR, "title_levels.png"), 6, True)
    assets["terrain_pointer_grey"] = load_image(os.path.join(settings.UI_DIR, "terrain_pointer_grey.png"), 1, True)

    assets["terrain_badges"] = {
        "bayou": load_image(os.path.join(settings.UI_DIR, "terrain_badge_bayou.png"), 1, True),
        "marsh": load_image(os.path.join(settings.UI_DIR, "terrain_badge_marsh.png"), 1, True),
        "fen": load_image(os.path.join(settings.UI_DIR, "terrain_badge_fen.png"), 1, True),
    }

    level_cards_selected = []
    level_cards_unlocked = []
    level_cards_locked = []
    for lv_num in range(1, 7):
        num_str = str(lv_num)
        level_cards_selected.append(load_image(os.path.join(settings.UI_DIR, "level_card_" + num_str + "_selected.png"), 1, True))
        level_cards_unlocked.append(load_image(os.path.join(settings.UI_DIR, "level_card_" + num_str + "_unlocked.png"), 1, True))
        level_cards_locked.append(load_image(os.path.join(settings.UI_DIR, "level_card_" + num_str + "_locked.png"), 1, True))

    assets["level_cards_selected"] = level_cards_selected
    assets["level_cards_unlocked"] = level_cards_unlocked
    assets["level_cards_locked"] = level_cards_locked
    assets["level_card_shadow"] = make_shadow_surface(
        level_cards_selected[0].get_width(),
        level_cards_selected[0].get_height(),
        175,
    )

    # Live animated ugly alien/boss preview sprites for all 6 level cards (64x64)
    lv4_path = os.path.join(settings.SPRITES_DIR, "alien_lv4_yellow_sheet.png")
    assets["level_enemy_frames"] = [
        load_sheet_row(lv1_path, 32, 32, 0, 4, 2),   # Level 1: Easy Green
        load_sheet_row(lv2_path, 32, 32, 0, 4, 2),   # Level 2: Easy+ Green
        load_sheet_row(lv3_path, 32, 32, 0, 4, 2),   # Level 3: Normal Yellow
        load_sheet_row(lv4_path, 32, 32, 0, 4, 2),   # Level 4: Normal+ Yellow
        load_sheet_row(lv5_path, 32, 32, 0, 4, 2),   # Level 5: Harder Red
        load_sheet_row(boss_path, 64, 64, 0, 4, 1),  # Final Boss: Purple
    ]

    # ---------------- CHARACTER SELECTION ASSETS (Design 1: 4 Classic Cards) ----------------
    assets["title_character"] = screens.render_3d_pixel_text(
        "SELECT CHARACTER",
        5,
        (252, 252, 255),
        (216, 210, 246),
        (146, 126, 204),
        (68, 52, 114),
        (14, 12, 26),
    )
    assets["char_subtitle"] = screens.render_pixel_text("CHOOSE YOUR BOZO HUNTER", 2, (242, 212, 128))
    assets["char_card_selected"] = build_hero_card_surface(200, 344, True)
    assets["char_card_normal"] = build_hero_card_surface(200, 344, False)
    assets["char_card_shadow"] = make_shadow_surface(200, 344, 185)

    feet_shadow = pygame.Surface((68, 18), pygame.SRCALPHA)
    pygame.draw.ellipse(feet_shadow, (0, 0, 0, 125), (0, 0, 68, 18))
    assets["char_feet_shadow"] = feet_shadow

    assets["char_stages_sel"] = {
        "bayou": build_hero_stage_surface(assets["tiles_bayou"], 176, 168, True),
        "fen": build_hero_stage_surface(assets["tiles_fen"], 176, 168, True),
    }
    assets["char_stages_dim"] = {
        "bayou": build_hero_stage_surface(assets["tiles_bayou"], 176, 168, False),
        "fen": build_hero_stage_surface(assets["tiles_fen"], 176, 168, False),
    }

    assets["char_walk_4x"] = {}
    assets["char_icon_1x"] = {}
    for hero_key in settings.HERO_KEYS:
        hero_sheet = os.path.join(settings.SPRITES_DIR, settings.HERO_DATA[hero_key]["sheet"])
        assets["char_walk_4x"][hero_key] = load_sheet_row(hero_sheet, 32, 32, 0, 4, 4)
        assets["char_icon_1x"][hero_key] = load_sheet_row(hero_sheet, 32, 32, 0, 1, 1)[0]

    return assets


def create_landing_state(assets):
    """Create initial positions, selection indices, and timers for menu screens."""
    panel_rect = assets["panel_box"].get_rect()
    panel_rect.centerx = settings.SCREEN_WIDTH // 2
    panel_rect.top = 362

    play_rect = assets["btn_play_selected"].get_rect()
    play_rect.centerx = settings.SCREEN_WIDTH // 2
    play_rect.top = panel_rect.top + 26

    controls_rect = assets["btn_controls_normal"].get_rect()
    controls_rect.centerx = settings.SCREEN_WIDTH // 2
    controls_rect.top = play_rect.bottom + 18

    back_rect = assets["btn_back_selected"].get_rect()
    back_rect.centerx = settings.SCREEN_WIDTH // 2
    back_rect.top = 522

    # 4 evenly spaced Character Selection card rectangles (Design 1: 4 Classic Cards)
    char_w = 200
    char_h = 344
    char_gap = 20
    char_total_w = char_w * 4 + char_gap * 3
    char_start_x = (settings.SCREEN_WIDTH - char_total_w) // 2
    char_base_y = 154

    char_card_rects = []
    for idx in range(4):
        rect = pygame.Rect(char_start_x + idx * (char_w + char_gap), char_base_y, char_w, char_h)
        char_card_rects.append(rect)

    # 3 evenly spaced Terrain Selection card rectangles
    card_w = assets["terrain_cards_selected"][0].get_width()
    card_h = assets["terrain_cards_selected"][0].get_height()
    card_gap = 28
    total_w = card_w * 3 + card_gap * 2
    start_x = (settings.SCREEN_WIDTH - total_w) // 2
    base_y = 148

    terrain_card_rects = []
    for idx in range(3):
        rect = pygame.Rect(start_x + idx * (card_w + card_gap), base_y, card_w, card_h)
        terrain_card_rects.append(rect)

    terrain_back_rect = assets["btn_back_normal"].get_rect()
    terrain_back_rect.centerx = settings.SCREEN_WIDTH // 2
    terrain_back_rect.top = 526

    # 6 Level / Difficulty Selection card rectangles in a 3x2 grid
    lv_w = assets["level_cards_selected"][0].get_width()
    lv_h = assets["level_cards_selected"][0].get_height()
    lv_gx = 30
    lv_gy = 26
    lv_start_x = (settings.SCREEN_WIDTH - (lv_w * 3 + lv_gx * 2)) // 2
    lv_start_y = 148

    level_card_rects = []
    for idx in range(6):
        row = idx // 3
        col = idx % 3
        rect = pygame.Rect(
            lv_start_x + col * (lv_w + lv_gx),
            lv_start_y + row * (lv_h + lv_gy),
            lv_w,
            lv_h,
        )
        level_card_rects.append(rect)

    state = {
        "selected": 0,              # Landing Page: 0 = PLAY, 1 = CONTROLS
        "hero_index": 0,            # Character Select: 0..3 (Stickman + Rene's squad)
        "hero_focus_back": False,
        "chosen_hero": "stickman",  # Saved playable character key
        "terrain_index": 0,         # Terrain Select: 0 = bayou, 1 = marsh, 2 = fen
        "terrain_focus_back": False,
        "chosen_terrain": "bayou",  # Saved terrain key for gameplay levels
        "level_index": 0,           # Level Select: 0..4 = Levels 1..5, 5 = Boss
        "level_focus_back": False,
        "chosen_level": 1,          # Saved level number (1..5 or 6 = Boss)
        "lock_shake_index": -1,     # Index of locked card currently shaking
        "lock_shake_timer": 0.0,    # Countdown for locked card shake feedback
        "time": 0.0,                # total elapsed seconds (updated with dt)
        "anim_timer": 0.0,          # timer for sprite animation frames
        "anim_frame": 0,            # current frame index (0 to 3)
        "water_timer": 0.0,         # timer for swamp lagoon/pool ripple
        "water_frame": 0,           # 0 or 1
        "panel_rect": panel_rect,
        "play_rect": play_rect,
        "controls_rect": controls_rect,
        "back_rect": back_rect,
        "char_card_rects": char_card_rects,
        "terrain_card_rects": terrain_card_rects,
        "terrain_back_rect": terrain_back_rect,
        "level_card_rects": level_card_rects,
    }
    return state


def handle_landing_event(event, state, sounds=None):
    """Handle one-time keyboard and mouse input on the Landing Page.

    Returns the next screen name ('terrain_select' or 'controls'), or None.
    """
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_UP or event.key == pygame.K_w:
            state["selected"] = (state["selected"] - 1) % 2
            sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            state["selected"] = (state["selected"] + 1) % 2
            sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            sound.play_sfx(sounds, "menu_select")
            if state["selected"] == 0:
                state["hero_focus_back"] = False
                return "character_select"
            else:
                return "controls"

    elif event.type == pygame.MOUSEMOTION:
        old_sel = state["selected"]
        if state["play_rect"].collidepoint(event.pos):
            state["selected"] = 0
        elif state["controls_rect"].collidepoint(event.pos):
            state["selected"] = 1
        if state["selected"] != old_sel:
            sound.play_sfx(sounds, "menu_move")

    elif event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1:
            if state["play_rect"].collidepoint(event.pos):
                state["selected"] = 0
                state["hero_focus_back"] = False
                sound.play_sfx(sounds, "menu_select")
                return "character_select"
            elif state["controls_rect"].collidepoint(event.pos):
                state["selected"] = 1
                sound.play_sfx(sounds, "menu_select")
                return "controls"

    return None


def handle_character_event(event, state, sounds=None):
    """Handle keyboard and mouse input on the Character Selection screen.

    Returns 'terrain_select' when a character is chosen, 'landing' on Back/Esc, or None.
    """
    card_rects = state["char_card_rects"]
    back_rect = state["terrain_back_rect"]
    total = len(settings.HERO_KEYS)

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_LEFT or event.key == pygame.K_a:
            state["hero_focus_back"] = False
            state["hero_index"] = (state["hero_index"] - 1) % total
            sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
            state["hero_focus_back"] = False
            state["hero_index"] = (state["hero_index"] + 1) % total
            sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            if not state["hero_focus_back"]:
                state["hero_focus_back"] = True
                sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_UP or event.key == pygame.K_w:
            if state["hero_focus_back"]:
                state["hero_focus_back"] = False
                sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_ESCAPE or event.key == pygame.K_BACKSPACE:
            sound.play_sfx(sounds, "menu_select")
            return "landing"
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            sound.play_sfx(sounds, "menu_select")
            if state["hero_focus_back"]:
                return "landing"
            else:
                state["chosen_hero"] = settings.HERO_KEYS[state["hero_index"]]
                state["terrain_focus_back"] = False
                return "terrain_select"

    elif event.type == pygame.MOUSEMOTION:
        old_idx = state["hero_index"]
        old_back = state["hero_focus_back"]
        if back_rect.collidepoint(event.pos):
            state["hero_focus_back"] = True
        else:
            for idx in range(total):
                hover_rect = card_rects[idx].move(0, -10)
                if card_rects[idx].collidepoint(event.pos) or hover_rect.collidepoint(event.pos):
                    state["hero_index"] = idx
                    state["hero_focus_back"] = False
                    break
        if state["hero_index"] != old_idx or state["hero_focus_back"] != old_back:
            sound.play_sfx(sounds, "menu_move")

    elif event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1:
            if back_rect.collidepoint(event.pos):
                sound.play_sfx(sounds, "menu_select")
                return "landing"
            for idx in range(total):
                hover_rect = card_rects[idx].move(0, -10)
                if card_rects[idx].collidepoint(event.pos) or hover_rect.collidepoint(event.pos):
                    state["hero_index"] = idx
                    state["hero_focus_back"] = False
                    state["chosen_hero"] = settings.HERO_KEYS[idx]
                    state["terrain_focus_back"] = False
                    sound.play_sfx(sounds, "menu_select")
                    return "terrain_select"

    return None


def handle_controls_event(event, state, sounds=None):
    """Handle keyboard and mouse input on the Controls screen.

    Returns 'landing' when the user presses Back/Esc/Enter or clicks < BACK.
    """
    if event.type == pygame.KEYDOWN:
        if (
            event.key == pygame.K_ESCAPE
            or event.key == pygame.K_RETURN
            or event.key == pygame.K_SPACE
            or event.key == pygame.K_BACKSPACE
        ):
            sound.play_sfx(sounds, "menu_select")
            return "landing"

    elif event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1:
            if state["back_rect"].collidepoint(event.pos):
                sound.play_sfx(sounds, "menu_select")
                return "landing"

    return None


def handle_terrain_event(event, state, sounds=None):
    """Handle keyboard and mouse input on the Terrain Selection screen.

    Returns 'level_select' when a terrain is chosen, 'landing' on Back/Esc, or None.
    """
    card_rects = state["terrain_card_rects"]
    back_rect = state["terrain_back_rect"]

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_LEFT or event.key == pygame.K_a:
            state["terrain_focus_back"] = False
            state["terrain_index"] = (state["terrain_index"] - 1) % 3
            sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
            state["terrain_focus_back"] = False
            state["terrain_index"] = (state["terrain_index"] + 1) % 3
            sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            if not state["terrain_focus_back"]:
                state["terrain_focus_back"] = True
                sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_UP or event.key == pygame.K_w:
            if state["terrain_focus_back"]:
                state["terrain_focus_back"] = False
                sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_ESCAPE or event.key == pygame.K_BACKSPACE:
            sound.play_sfx(sounds, "menu_select")
            state["hero_focus_back"] = False
            return "character_select"
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            sound.play_sfx(sounds, "menu_select")
            if state["terrain_focus_back"]:
                state["hero_focus_back"] = False
                return "character_select"
            else:
                state["chosen_terrain"] = TERRAIN_KEYS[state["terrain_index"]]
                state["level_focus_back"] = False
                return "level_select"

    elif event.type == pygame.MOUSEMOTION:
        old_idx = state["terrain_index"]
        old_back = state["terrain_focus_back"]
        if back_rect.collidepoint(event.pos):
            state["terrain_focus_back"] = True
        else:
            for idx in range(3):
                hover_rect = card_rects[idx].move(0, -10)
                if card_rects[idx].collidepoint(event.pos) or hover_rect.collidepoint(event.pos):
                    state["terrain_index"] = idx
                    state["terrain_focus_back"] = False
                    break
        if state["terrain_index"] != old_idx or state["terrain_focus_back"] != old_back:
            sound.play_sfx(sounds, "menu_move")

    elif event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1:
            if back_rect.collidepoint(event.pos):
                sound.play_sfx(sounds, "menu_select")
                state["hero_focus_back"] = False
                return "character_select"
            for idx in range(3):
                hover_rect = card_rects[idx].move(0, -10)
                if card_rects[idx].collidepoint(event.pos) or hover_rect.collidepoint(event.pos):
                    state["terrain_index"] = idx
                    state["terrain_focus_back"] = False
                    state["chosen_terrain"] = TERRAIN_KEYS[idx]
                    state["level_focus_back"] = False
                    sound.play_sfx(sounds, "menu_select")
                    return "level_select"

    return None


def try_open_level(idx, state, sounds=None):
    """Open level idx+1 if unlocked; otherwise trigger locked shake + buzz feedback."""
    level_num = idx + 1
    if can_select(level_num):
        state["chosen_level"] = level_num
        sound.play_sfx(sounds, "menu_select")
        if level_num == 6:
            return "play_boss"
        return "play_level"
    else:
        state["lock_shake_index"] = idx
        state["lock_shake_timer"] = 0.28
        sound.play_sfx(sounds, "locked")
        return None


def handle_level_select_event(event, state, sounds=None):
    """Handle keyboard and mouse input on the Level / Difficulty Selection screen.

    Enforces the lock rule: locked levels look grey and cannot be chosen.
    """
    card_rects = state["level_card_rects"]
    back_rect = state["terrain_back_rect"]

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_LEFT or event.key == pygame.K_a:
            state["level_focus_back"] = False
            row = state["level_index"] // 3
            col = (state["level_index"] % 3 - 1) % 3
            state["level_index"] = row * 3 + col
            sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
            state["level_focus_back"] = False
            row = state["level_index"] // 3
            col = (state["level_index"] % 3 + 1) % 3
            state["level_index"] = row * 3 + col
            sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            if not state["level_focus_back"]:
                if state["level_index"] < 3:
                    state["level_index"] = state["level_index"] + 3
                else:
                    state["level_focus_back"] = True
                sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_UP or event.key == pygame.K_w:
            if state["level_focus_back"]:
                state["level_focus_back"] = False
                sound.play_sfx(sounds, "menu_move")
            elif state["level_index"] >= 3:
                state["level_index"] = state["level_index"] - 3
                sound.play_sfx(sounds, "menu_move")
        elif event.key == pygame.K_ESCAPE or event.key == pygame.K_BACKSPACE:
            sound.play_sfx(sounds, "menu_select")
            return "terrain_select"
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            if state["level_focus_back"]:
                sound.play_sfx(sounds, "menu_select")
                return "terrain_select"
            return try_open_level(state["level_index"], state, sounds)

    elif event.type == pygame.MOUSEMOTION:
        old_idx = state["level_index"]
        old_back = state["level_focus_back"]
        if back_rect.collidepoint(event.pos):
            state["level_focus_back"] = True
        else:
            for idx in range(6):
                hover_rect = card_rects[idx].move(0, -6)
                if card_rects[idx].collidepoint(event.pos) or hover_rect.collidepoint(event.pos):
                    state["level_index"] = idx
                    state["level_focus_back"] = False
                    break
        if state["level_index"] != old_idx or state["level_focus_back"] != old_back:
            sound.play_sfx(sounds, "menu_move")

    elif event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1:
            if back_rect.collidepoint(event.pos):
                sound.play_sfx(sounds, "menu_select")
                return "terrain_select"
            for idx in range(6):
                hover_rect = card_rects[idx].move(0, -6)
                if card_rects[idx].collidepoint(event.pos) or hover_rect.collidepoint(event.pos):
                    state["level_index"] = idx
                    state["level_focus_back"] = False
                    return try_open_level(idx, state, sounds)

    return None


def update_landing(dt, state):
    """Update menu, Controls, Terrain, and Level Select animations using dt."""
    state["time"] = state["time"] + dt

    # Advance sprite animation frames
    state["anim_timer"] = state["anim_timer"] + dt
    if state["anim_timer"] >= settings.ALIEN_ANIM_SPEED:
        state["anim_timer"] = state["anim_timer"] - settings.ALIEN_ANIM_SPEED
        state["anim_frame"] = (state["anim_frame"] + 1) % 4

    # Advance swamp water ripple frame
    state["water_timer"] = state["water_timer"] + dt
    if state["water_timer"] >= settings.WATER_ANIM_SPEED:
        state["water_timer"] = state["water_timer"] - settings.WATER_ANIM_SPEED
        state["water_frame"] = (state["water_frame"] + 1) % 2

    # Tick down locked-card shake feedback timer
    if state["lock_shake_timer"] > 0.0:
        state["lock_shake_timer"] = state["lock_shake_timer"] - dt
        if state["lock_shake_timer"] <= 0.0:
            state["lock_shake_timer"] = 0.0
            state["lock_shake_index"] = -1


def draw_tiled_swamp(screen, assets, water_frame):
    """Draw the tiled Midnight Fen swamp ground, lagoon, wooden pier, and ruins."""
    tiles_fen = assets["tiles_fen"]
    tiles_bayou = assets["tiles_bayou"]

    for row in range(3, 10):
        tile_y = row * settings.TILE_SIZE
        for col in range(15):
            tile_x = col * settings.TILE_SIZE

            if (row == 3 or row == 4) and (col >= 3 and col <= 11):
                if (row + col + water_frame) % 2 == 0:
                    tile = tiles_fen[2]
                else:
                    tile = tiles_fen[3]
            elif row == 7 and (col >= 4 and col <= 10):
                tile = tiles_bayou[4]
            elif row >= 8 and (col >= 4 and col <= 10):
                tile = tiles_fen[4]
            elif (row, col) in DEAD_TREE_TILES:
                tile = tiles_fen[5]
            elif (row + col) % 3 == 0:
                tile = tiles_fen[1]
            else:
                tile = tiles_fen[0]

            screen.blit(tile, (tile_x, tile_y))


def draw_dimmed_fen_backdrop(screen, assets, start_row, tree_tiles, sky_key, scrim_key):
    """Draw the dimmed Midnight Fen swamp floor, sky, and scrim (reused by sub-menus)."""
    tiles_fen = assets["tiles_fen"]

    for row in range(start_row, 10):
        tile_y = row * settings.TILE_SIZE
        for col in range(15):
            tile_x = col * settings.TILE_SIZE
            if (row, col) in tree_tiles:
                tile = tiles_fen[5]
            elif (row + col) % 3 == 0:
                tile = tiles_fen[1]
            else:
                tile = tiles_fen[0]
            screen.blit(tile, (tile_x, tile_y))

    screen.blit(assets[sky_key], (0, 0))
    screen.blit(assets[scrim_key], (0, 0))


def draw_pixel_fireflies(screen, elapsed_time, points):
    """Draw crisp pixelated swamp fireflies gently bobbing up and down."""
    for base_x, base_y, phase in points:
        bob_y = int(math.sin(elapsed_time * 2.2 + phase) * 4)
        fx = base_x
        fy = base_y + bob_y

        pygame.draw.rect(screen, settings.COLOR_FIREFLY_HALO, (fx - 4, fy, 4, 4))
        pygame.draw.rect(screen, settings.COLOR_FIREFLY_HALO, (fx + 4, fy, 4, 4))
        pygame.draw.rect(screen, settings.COLOR_FIREFLY_HALO, (fx, fy - 4, 4, 4))
        pygame.draw.rect(screen, settings.COLOR_FIREFLY_HALO, (fx, fy + 4, 4, 4))
        pygame.draw.rect(screen, settings.COLOR_FIREFLY_CORE, (fx, fy, 4, 4))


def draw_selector_arrows(screen, assets, target_rect, elapsed_time):
    """Draw bouncing purple pixel arrows flanking the active button."""
    arrow_shift = int(math.sin(elapsed_time * 6.0) * 2)
    arrow_y = target_rect.centery - assets["arrow_right"].get_height() // 2
    screen.blit(assets["arrow_right"], (target_rect.left - 34 + arrow_shift, arrow_y))
    screen.blit(assets["arrow_left"], (target_rect.right + 10 - arrow_shift, arrow_y))


def draw_landing(screen, assets, state):
    """Draw the complete pixelated Ugly Bozos landing page."""
    draw_tiled_swamp(screen, assets, state["water_frame"])
    screen.blit(assets["sky"], (0, 0))

    frame_i = state["anim_frame"]
    boss_bob = int(math.sin(state["time"] * 2.5) * 3)
    boss_x = settings.SCREEN_WIDTH // 2 - 96
    screen.blit(assets["boss_frames"][frame_i], (boss_x, 138 + boss_bob))

    screen.blit(assets["alien_lv1_frames"][frame_i], (128, 322))
    screen.blit(assets["alien_lv2_frames"][(frame_i + 1) % 4], (88, 448))
    screen.blit(assets["alien_lv3_frames"][(frame_i + 2) % 4], (740, 316))
    screen.blit(assets["alien_lv5_frames"][(frame_i + 3) % 4], (790, 444))

    draw_pixel_fireflies(screen, state["time"], FIREFLY_POINTS)

    logo_rect = assets["title_logo"].get_rect()
    logo_rect.centerx = settings.SCREEN_WIDTH // 2
    logo_rect.top = 18
    screen.blit(assets["title_logo"], logo_rect)

    tag_rect = assets["title_tagline"].get_rect()
    tag_rect.centerx = settings.SCREEN_WIDTH // 2
    tag_rect.top = 108
    screen.blit(assets["title_tagline"], tag_rect)

    panel_rect = state["panel_rect"]
    screen.blit(assets["panel_shadow"], (panel_rect.left + 6, panel_rect.top + 6))
    screen.blit(assets["panel_box"], panel_rect)

    play_rect = state["play_rect"]
    controls_rect = state["controls_rect"]

    if state["selected"] == 0:
        screen.blit(assets["btn_play_selected"], play_rect)
        screen.blit(assets["btn_controls_normal"], controls_rect)
        active_rect = play_rect
    else:
        screen.blit(assets["btn_play_normal"], play_rect)
        screen.blit(assets["btn_controls_selected"], controls_rect)
        active_rect = controls_rect

    draw_selector_arrows(screen, assets, active_rect, state["time"])


def draw_controls(screen, assets, state):
    """Draw the pixelated Controls introduction screen with live animated sprites."""
    frame_i = state["anim_frame"]

    draw_dimmed_fen_backdrop(screen, assets, 3, CONTROLS_TREE_TILES, "sky", "controls_scrim")
    draw_pixel_fireflies(screen, state["time"], CONTROLS_FIREFLIES)

    title_rect = assets["title_controls"].get_rect()
    title_rect.centerx = settings.SCREEN_WIDTH // 2
    title_rect.top = 22
    screen.blit(assets["title_controls"], title_rect)

    left_x = 40
    right_x = 494
    panel_y = 128

    screen.blit(assets["controls_panel_shadow"], (left_x + 6, panel_y + 6))
    screen.blit(assets["controls_left_panel"], (left_x, panel_y))

    screen.blit(assets["controls_panel_shadow"], (right_x + 6, panel_y + 6))
    screen.blit(assets["controls_right_panel"], (right_x, panel_y))

    # Left panel live Stickman animations (Move demo + Shoot demo)
    screen.blit(assets["ctrl_stick_walk"][frame_i], (left_x + 338, panel_y + 74))
    screen.blit(assets["ctrl_stick_shoot"][frame_i], (left_x + 314, panel_y + 170))
    screen.blit(assets["ctrl_bullet_normal"][frame_i], (left_x + 378, panel_y + 188))

    # Right panel live animated Power-Up badges (including Shield) and matching Bullets
    for row_index in range(6):
        row_y = panel_y + 54 + row_index * 31
        pu_frames = assets["ctrl_powerups"][row_index]
        screen.blit(pu_frames[(frame_i + row_index) % 4], (right_x + 22, row_y))

        if row_index < 4:
            bul_frames = assets["ctrl_bullets"][row_index]
            screen.blit(bul_frames[(frame_i + row_index) % 4], (right_x + 76, row_y))

    # Right panel live animated Enemy Difficulty showcase
    for col_index in range(4):
        enemy_x = right_x + 26 + col_index * 98 + 8
        enemy_y = panel_y + 274
        enemy_frames = assets["ctrl_enemies"][col_index]
        screen.blit(enemy_frames[(frame_i + col_index) % 4], (enemy_x, enemy_y))

    back_rect = state["back_rect"]
    screen.blit(assets["btn_back_shadow"], (back_rect.left + 4, back_rect.top + 4))
    screen.blit(assets["btn_back_selected"], back_rect)
    draw_selector_arrows(screen, assets, back_rect, state["time"])


def draw_chosen_hero_badge(screen, assets, state):
    """Draw a compact bottom-left pill showing the chosen hero sprite and name."""
    hero_key = state["chosen_hero"]
    hero_info = settings.HERO_DATA[hero_key]
    icon = assets["char_icon_1x"][hero_key]
    name_surf = screens.render_pixel_text(hero_info["name"], 2, hero_info["accent"])
    lbl_surf = screens.render_pixel_text("HERO", 1, (165, 178, 210))

    pill_w = 50 + max(name_surf.get_width(), lbl_surf.get_width()) + 14
    pill_rect = pygame.Rect(24, 534, pill_w, 44)

    pygame.draw.rect(screen, (14, 18, 32), pill_rect)
    pygame.draw.rect(screen, hero_info["accent"], pill_rect, 2)
    pygame.draw.rect(screen, (24, 30, 48), pill_rect.inflate(-4, -4))

    screen.blit(icon, (pill_rect.left + 8, pill_rect.top + 6))
    screen.blit(lbl_surf, (pill_rect.left + 46, pill_rect.top + 6))
    screen.blit(name_surf, (pill_rect.left + 46, pill_rect.top + 20))


def draw_character_select(screen, assets, state):
    """Draw the Character Selection screen (Design 1: 4 Classic Swamp Cards)."""
    # 1. Dimmed Midnight Fen swamp backdrop and bobbing fireflies
    draw_dimmed_fen_backdrop(screen, assets, 2, TERRAIN_TREE_TILES, "terrain_sky", "terrain_scrim")
    draw_pixel_fireflies(screen, state["time"], TERRAIN_FIREFLIES)

    # 2. Chunky 3D "SELECT CHARACTER" title and subtitle
    title_img = assets["title_character"]
    screen.blit(title_img, (settings.SCREEN_WIDTH // 2 - title_img.get_width() // 2, 20))

    sub_img = assets["char_subtitle"]
    screen.blit(sub_img, (settings.SCREEN_WIDTH // 2 - sub_img.get_width() // 2, 86))

    # 3. Four vertical swamp hero cards (STICKMAN, TITO NI RENE, TITA NI RENE, MAMA NI RENE)
    frame_i = state["anim_frame"]
    pointer_bob = int(math.sin(state["time"] * 5.0) * 3)

    for idx in range(len(settings.HERO_KEYS)):
        hero_key = settings.HERO_KEYS[idx]
        hero_info = settings.HERO_DATA[hero_key]
        base_rect = state["char_card_rects"][idx]
        is_selected = (not state["hero_focus_back"]) and (state["hero_index"] == idx)

        cx = base_rect.left
        if is_selected:
            cy = base_rect.top - 10
            card_img = assets["char_card_selected"]
            stage_img = assets["char_stages_sel"][hero_info["stage"]]
            hero_sprite = assets["char_walk_4x"][hero_key][frame_i]
        else:
            cy = base_rect.top
            card_img = assets["char_card_normal"]
            stage_img = assets["char_stages_dim"][hero_info["stage"]]
            hero_sprite = assets["char_walk_4x"][hero_key][0]

        card_cx = cx + base_rect.width // 2

        # Drop shadow, card frame, and mini swamp stage window
        screen.blit(assets["char_card_shadow"], (cx + 6, cy + 6))
        screen.blit(card_img, (cx, cy))
        screen.blit(stage_img, (cx + 12, cy + 14))

        # Soft shadow under feet + 4x Hero Sprite
        screen.blit(assets["char_feet_shadow"], (card_cx - 34, cy + 152))
        sprite_rect = hero_sprite.get_rect(center=(card_cx, cy + 102))
        screen.blit(hero_sprite, sprite_rect)

        # Crisp Hero Name + subtle accent divider + style tagline
        if is_selected:
            name_col = (255, 255, 255)
            tag_col = hero_info["accent"]
        else:
            name_col = hero_info["accent"]
            tag_col = (172, 184, 212)

        name_surf = screens.render_pixel_text(hero_info["name"], 2, name_col)
        screen.blit(name_surf, (card_cx - name_surf.get_width() // 2, cy + 202))

        div_col = hero_info["accent"] if is_selected else (64, 74, 102)
        pygame.draw.line(screen, div_col, (card_cx - 56, cy + 226), (card_cx + 56, cy + 226), 2)

        tag_surf = screens.render_pixel_text(hero_info["tag"], 2, tag_col)
        screen.blit(tag_surf, (card_cx - tag_surf.get_width() // 2, cy + 238))

        # Hovering lavender pixel pointer above the selected hero card
        if is_selected:
            ptr = assets["terrain_pointer"]
            ptr_x = card_cx - ptr.get_width() // 2
            ptr_y = cy - 26 + pointer_bob
            screen.blit(ptr, (ptr_x, ptr_y))

    # 4. Bottom centered pixelated < BACK button
    back_rect = state["terrain_back_rect"]
    screen.blit(assets["btn_back_shadow"], (back_rect.left + 4, back_rect.top + 4))
    if state["hero_focus_back"]:
        screen.blit(assets["btn_back_selected"], back_rect)
        draw_selector_arrows(screen, assets, back_rect, state["time"])
    else:
        screen.blit(assets["btn_back_normal"], back_rect)


def draw_terrain_select(screen, assets, state):
    """Draw the pixelated Terrain Selection screen with 3 animated swamp choices."""
    # 1. Dimmed Midnight Fen swamp backdrop and fireflies
    draw_dimmed_fen_backdrop(screen, assets, 2, TERRAIN_TREE_TILES, "terrain_sky", "terrain_scrim")
    draw_pixel_fireflies(screen, state["time"], TERRAIN_FIREFLIES)

    # 2. Chunky 3D "SELECT TERRAIN" title
    title_rect = assets["title_terrain"].get_rect()
    title_rect.centerx = settings.SCREEN_WIDTH // 2
    title_rect.top = 24
    screen.blit(assets["title_terrain"], title_rect)

    # 3. Three pixelated swamp terrain cards (Bayou, Toxic Marsh, Midnight Fen)
    water_i = state["water_frame"]
    pointer_bob = int(math.sin(state["time"] * 5.0) * 3)

    for idx in range(3):
        base_rect = state["terrain_card_rects"][idx]
        is_selected = (not state["terrain_focus_back"]) and (state["terrain_index"] == idx)

        cx = base_rect.left
        if is_selected:
            cy = base_rect.top - 10
            card_img = assets["terrain_cards_selected"][idx]
        else:
            cy = base_rect.top
            card_img = assets["terrain_cards_normal"][idx]

        # Drop shadow, card frame, and live rippling tiled terrain preview
        screen.blit(assets["terrain_card_shadow"], (cx + 6, cy + 6))
        screen.blit(card_img, (cx, cy))
        preview_img = assets["terrain_previews"][idx][water_i]
        screen.blit(preview_img, (cx + 18, cy + 18))

        # Hovering purple pixel pointer above the active terrain card
        if is_selected:
            ptr = assets["terrain_pointer"]
            ptr_x = cx + base_rect.width // 2 - ptr.get_width() // 2
            ptr_y = cy - 26 + pointer_bob
            screen.blit(ptr, (ptr_x, ptr_y))

    # 4. Bottom centered pixelated < BACK button and chosen hero badge
    back_rect = state["terrain_back_rect"]
    screen.blit(assets["btn_back_shadow"], (back_rect.left + 4, back_rect.top + 4))
    if state["terrain_focus_back"]:
        screen.blit(assets["btn_back_selected"], back_rect)
        draw_selector_arrows(screen, assets, back_rect, state["time"])
    else:
        screen.blit(assets["btn_back_normal"], back_rect)
    draw_chosen_hero_badge(screen, assets, state)


def draw_level_select(screen, assets, state):
    """Draw the Level / Difficulty Selection screen (3x2 grid with grey locked levels)."""
    # 1. Dimmed Midnight Fen swamp backdrop and fireflies
    draw_dimmed_fen_backdrop(screen, assets, 2, TERRAIN_TREE_TILES, "terrain_sky", "terrain_scrim")
    draw_pixel_fireflies(screen, state["time"], TERRAIN_FIREFLIES)

    # 2. Chunky 3D "SELECT LEVEL" title and chosen terrain badge
    title_rect = assets["title_levels"].get_rect()
    title_rect.centerx = settings.SCREEN_WIDTH // 2
    title_rect.top = 18
    screen.blit(assets["title_levels"], title_rect)

    badge_img = assets["terrain_badges"][state["chosen_terrain"]]
    badge_rect = badge_img.get_rect()
    badge_rect.centerx = settings.SCREEN_WIDTH // 2
    badge_rect.top = 100
    screen.blit(badge_img, badge_rect)

    # 3. Draw all 6 Level / Difficulty cards
    frame_i = state["anim_frame"]
    pointer_bob = int(math.sin(state["time"] * 5.0) * 3)

    for idx in range(6):
        base_rect = state["level_card_rects"][idx]
        is_unlocked = can_select(idx + 1)
        is_focused = (not state["level_focus_back"]) and (state["level_index"] == idx)

        cx = base_rect.left
        cy = base_rect.top

        # Shake horizontally if the player tried to pick a locked card
        if state["lock_shake_index"] == idx and state["lock_shake_timer"] > 0.0:
            cx = cx + int(math.sin(state["lock_shake_timer"] * 55.0) * 6)

        if is_unlocked and is_focused:
            cy = cy - 6
            card_img = assets["level_cards_selected"][idx]
        elif is_unlocked:
            card_img = assets["level_cards_unlocked"][idx]
        else:
            # Locked levels always stay grey (PDF Slide 3 & Slide 11)
            card_img = assets["level_cards_locked"][idx]

        # Card drop shadow and card frame
        screen.blit(assets["level_card_shadow"], (cx + 5, cy + 5))
        screen.blit(card_img, (cx, cy))

        # Live animated colorful ugly alien/boss sprite on unlocked cards
        if is_unlocked:
            enemy_frames = assets["level_enemy_frames"][idx]
            screen.blit(enemy_frames[(frame_i + idx) % 4], (cx + 18, cy + 46))

        # Hovering pointer above the focused card (purple if unlocked, grey if locked)
        if is_focused:
            if is_unlocked:
                ptr = assets["terrain_pointer"]
            else:
                ptr = assets["terrain_pointer_grey"]
            ptr_x = cx + base_rect.width // 2 - ptr.get_width() // 2
            ptr_y = cy - 24 + pointer_bob
            screen.blit(ptr, (ptr_x, ptr_y))

    # 4. Bottom centered pixelated < BACK button and chosen hero badge
    back_rect = state["terrain_back_rect"]
    screen.blit(assets["btn_back_shadow"], (back_rect.left + 4, back_rect.top + 4))
    if state["level_focus_back"]:
        screen.blit(assets["btn_back_selected"], back_rect)
        draw_selector_arrows(screen, assets, back_rect, state["time"])
    else:
        screen.blit(assets["btn_back_normal"], back_rect)
    draw_chosen_hero_badge(screen, assets, state)
