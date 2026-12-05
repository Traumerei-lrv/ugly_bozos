# screens.py
# Pixelated Pause, Winner Banner (Level Clear), Game Over, and Victory overlays for "Ugly Bozos",
# plus a simple shared blocky pixel-text helper used by the HUD and modals.

import math
import os
import pygame
import settings
import sound


# Simple 5x7 blocky pixel font dictionary (Minecraft-style crisp square pixels)
FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "!": ["010",   "010",   "010",   "010",   "010",   "000",   "010"],
    "s": ["0000",  "0000",  "0111",  "1000",  "0110",  "0001",  "1110"],
    " ": ["000",   "000",   "000",   "000",   "000",   "000",   "000"],
}

TEXT_CACHE = {}
OVERLAY_DIM = None
BANNER_SPARKLES = [
    (-258, -12, (255, 232, 95), 3, 0.0),
    (252,  -10, (255, 232, 95), 3, 1.4),
    (-96,  -26, (130, 245, 145), 2, 2.3),
    (92,   -26, (130, 245, 145), 2, 3.1),
]


def load_overlay_assets():
    """Load Winner Banner icons and selector arrows ONCE before the game loop (Lesson 3)."""
    assets = {}

    trophy_path = os.path.join(settings.UI_DIR, "icon_trophy.png")
    trophy_raw = pygame.image.load(trophy_path).convert_alpha()
    assets["trophy"] = pygame.transform.scale(trophy_raw, (trophy_raw.get_width() * 4, trophy_raw.get_height() * 4))

    star_full_raw = pygame.image.load(os.path.join(settings.UI_DIR, "icon_star_full.png")).convert_alpha()
    star_empty_raw = pygame.image.load(os.path.join(settings.UI_DIR, "icon_star_empty.png")).convert_alpha()
    assets["star_full"] = pygame.transform.scale(star_full_raw, (star_full_raw.get_width() * 3, star_full_raw.get_height() * 3))
    assets["star_full_big"] = pygame.transform.scale(star_full_raw, (star_full_raw.get_width() * 4, star_full_raw.get_height() * 4))
    assets["star_empty"] = pygame.transform.scale(star_empty_raw, (star_empty_raw.get_width() * 3, star_empty_raw.get_height() * 3))
    assets["star_empty_big"] = pygame.transform.scale(star_empty_raw, (star_empty_raw.get_width() * 4, star_empty_raw.get_height() * 4))

    heart_full_raw = pygame.image.load(os.path.join(settings.UI_DIR, "icon_heart_full.png")).convert_alpha()
    heart_empty_raw = pygame.image.load(os.path.join(settings.UI_DIR, "icon_heart_empty.png")).convert_alpha()
    assets["heart_full"] = pygame.transform.scale(heart_full_raw, (heart_full_raw.get_width() * 2, heart_full_raw.get_height() * 2))
    assets["heart_empty"] = pygame.transform.scale(heart_empty_raw, (heart_empty_raw.get_width() * 2, heart_empty_raw.get_height() * 2))

    arrow_raw = pygame.image.load(os.path.join(settings.UI_DIR, "selector_arrow.png")).convert_alpha()
    arrow_right = pygame.transform.scale(arrow_raw, (arrow_raw.get_width() * 3, arrow_raw.get_height() * 3))
    assets["arrow_right"] = arrow_right
    assets["arrow_left"] = pygame.transform.flip(arrow_right, True, False)

    crest_shadow = pygame.Surface((560, 366), pygame.SRCALPHA)
    crest_shadow.fill((4, 6, 12, 190))
    assets["crest_shadow"] = crest_shadow

    return assets


def render_3d_pixel_text(text, scale, top_col, mid_col, bot_col, extrude_col, outline_col=(10, 12, 22)):
    """Render chunky Minecraft-style 3D extruded pixel banner text and cache it."""
    upper_text = str(text).upper()
    cache_key = ("3d", upper_text, scale, top_col, mid_col, bot_col, extrude_col, outline_col)
    if cache_key in TEXT_CACHE:
        return TEXT_CACHE[cache_key]

    glyphs = []
    width_1x = 0
    for ch in upper_text:
        if ch in FONT_5X7:
            g = FONT_5X7[ch]
        else:
            g = FONT_5X7[" "]
        glyphs.append(g)
        width_1x = width_1x + len(g[0]) + 1

    if width_1x > 0:
        width_1x = width_1x - 1
    else:
        width_1x = 1

    pad_x = 2
    pad_y = 2
    ext = 2
    base = pygame.Surface((width_1x + pad_x * 2, 7 + pad_y * 2 + ext), pygame.SRCALPHA)

    # 1. Dark 1px outline around full extruded shape
    offsets = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)]
    for oy in range(ext + 1):
        for dx, dy in offsets:
            cx = pad_x + dx
            for g in glyphs:
                for r in range(7):
                    row_str = g[r]
                    for c in range(len(row_str)):
                        if row_str[c] == "1":
                            base.set_at((cx + c, pad_y + oy + dy + r), outline_col)
                cx = cx + len(g[0]) + 1

    # 2. 3D bottom extrusion block
    for oy in range(ext, 0, -1):
        cx = pad_x
        for g in glyphs:
            for r in range(7):
                row_str = g[r]
                for c in range(len(row_str)):
                    if row_str[c] == "1":
                        base.set_at((cx + c, pad_y + oy + r), extrude_col)
            cx = cx + len(g[0]) + 1

    # 3. Top face with 3-band pixel gradient
    cx = pad_x
    for g in glyphs:
        for r in range(7):
            if r <= 1:
                row_col = top_col
            elif r <= 4:
                row_col = mid_col
            else:
                row_col = bot_col
            row_str = g[r]
            for c in range(len(row_str)):
                if row_str[c] == "1":
                    base.set_at((cx + c, pad_y + r), row_col)
        cx = cx + len(g[0]) + 1

    scaled = pygame.transform.scale(base, (base.get_width() * scale, base.get_height() * scale))
    TEXT_CACHE[cache_key] = scaled
    return scaled


def render_pixel_text(text, scale, fg_color, shadow_color=(10, 12, 22)):
    """Render crisp blocky pixel text and cache it so drawing stays fast."""
    raw_text = str(text)
    cache_key = (raw_text, scale, fg_color, shadow_color)
    if cache_key in TEXT_CACHE:
        return TEXT_CACHE[cache_key]

    glyphs = []
    width_1x = 0
    for ch in raw_text:
        if ch in FONT_5X7:
            g = FONT_5X7[ch]
        elif ch.upper() in FONT_5X7:
            g = FONT_5X7[ch.upper()]
        else:
            g = FONT_5X7[" "]
        glyphs.append(g)
        width_1x = width_1x + len(g[0]) + 1

    if width_1x > 0:
        width_1x = width_1x - 1
    else:
        width_1x = 1

    if shadow_color is not None:
        pad = 1
    else:
        pad = 0

    base = pygame.Surface((width_1x + pad * 2, 7 + pad * 2), pygame.SRCALPHA)

    # Optional 1px hard drop shadow
    if shadow_color is not None:
        cx = pad + 1
        for g in glyphs:
            for r in range(7):
                row_str = g[r]
                for c in range(len(row_str)):
                    if row_str[c] == "1":
                        base.set_at((cx + c, pad + 1 + r), shadow_color)
            cx = cx + len(g[0]) + 1

    # Main crisp text pixels
    cx = pad
    for g in glyphs:
        for r in range(7):
            row_str = g[r]
            for c in range(len(row_str)):
                if row_str[c] == "1":
                    base.set_at((cx + c, pad + r), fg_color)
        cx = cx + len(g[0]) + 1

    scaled = pygame.transform.scale(base, (base.get_width() * scale, base.get_height() * scale))
    TEXT_CACHE[cache_key] = scaled
    return scaled


def get_dim_surface():
    """Create and reuse one dark translucent backdrop surface for overlays."""
    global OVERLAY_DIM
    if OVERLAY_DIM is None:
        OVERLAY_DIM = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SRCALPHA)
        OVERLAY_DIM.fill((6, 8, 16, 175))
    return OVERLAY_DIM


def create_overlay_state(mode, heading, subtext, border_color, buttons, score=None, input_lock=0.0):
    """Build a simple dictionary representing a pixelated modal overlay."""
    box_w = 340
    box_h = 380
    box_rect = pygame.Rect(0, 0, box_w, box_h)
    box_rect.center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2)

    if score is not None:
        btn_start_y = box_rect.top + 158
    else:
        btn_start_y = box_rect.top + 132

    button_rects = []
    for idx in range(len(buttons)):
        rect = pygame.Rect(box_rect.left + 44, btn_start_y + idx * 62, box_w - 88, 46)
        button_rects.append(rect)

    state = {
        "mode": mode,
        "heading": heading,
        "subtext": subtext,
        "border_color": border_color,
        "buttons": buttons,         # list of (label, action_name)
        "button_rects": button_rects,
        "box_rect": box_rect,
        "selected": 0,
        "score": score,
        "anim_time": 0.0,
        "input_lock": input_lock,   # brief grace delay so shot-spam cannot skip screens
    }
    return state


def create_pause_overlay():
    """Pause modal (ESC resumes at exact frozen spot)."""
    buttons = [
        ("RESUME", "resume"),
        ("RESTART", "restart"),
        ("MAIN MENU", "landing"),
    ]
    return create_overlay_state(
        "pause", "PAUSED", "ESC TO RESUME", (195, 220, 255), buttons, None, 0.0
    )


def create_game_over_overlay(reason_text, score):
    """Game Over modal with Retry and Main Menu (PDF Slide 10)."""
    buttons = [
        ("RETRY", "restart"),
        ("MAIN MENU", "landing"),
    ]
    return create_overlay_state(
        "game_over", "GAME OVER", reason_text, settings.COLOR_HARDER, buttons, score, 0.75
    )


def create_level_clear_overlay(cleared_level, score, lives=3):
    """Design 2 Winner Banner (Crowned Stone Crest + Folded 3-Star Ribbon, no Stickman)."""
    if cleared_level < 5:
        next_label = "NEXT: LEVEL " + str(cleared_level + 1)
        sub = "LEVEL " + str(cleared_level + 1) + " UNLOCKED!"
    else:
        next_label = "NEXT: FINAL BOSS"
        sub = "FINAL BOSS UNLOCKED!"

    buttons = [
        (next_label, "next_stage"),
        ("LEVEL SELECT", "level_select"),
        ("MAIN MENU", "landing"),
    ]

    pw = 560
    ph = 366
    px = (settings.SCREEN_WIDTH - pw) // 2
    py = 148
    box_rect = pygame.Rect(px, py, pw, ph)

    cx = settings.SCREEN_WIDTH // 2
    btn_next = pygame.Rect(cx - 156, py + 194, 312, 50)
    btn_lvls = pygame.Rect(cx - 224, py + 262, 214, 42)
    btn_menu = pygame.Rect(cx + 10, py + 262, 214, 42)

    state = {
        "mode": "level_clear",
        "heading": "LEVEL " + str(cleared_level) + " WINNER!",
        "subtext": sub,
        "border_color": settings.COLOR_TIMER_GOLD,
        "buttons": buttons,
        "button_rects": [btn_next, btn_lvls, btn_menu],
        "box_rect": box_rect,
        "selected": 0,
        "score": score,
        "cleared_level": cleared_level,
        "lives": lives,
        "anim_time": 0.0,
        "input_lock": 0.75,         # prevents accidental clicks while finishing last enemy
    }
    return state


def update_overlay(dt, overlay):
    """Advance overlay animations and brief input-lock grace timer using dt."""
    if overlay is None:
        return
    if "anim_time" in overlay:
        overlay["anim_time"] = overlay["anim_time"] + dt
    if "input_lock" in overlay and overlay["input_lock"] > 0.0:
        overlay["input_lock"] = max(0.0, overlay["input_lock"] - dt)


def create_victory_overlay(score):
    """Victory modal after defeating Overlord Grotesqua (PDF Slide 10)."""
    buttons = [
        ("MAIN MENU", "landing"),
    ]
    return create_overlay_state(
        "victory",
        "VICTORY!",
        "UGLINESS CLEARED!",
        settings.COLOR_TIMER_CLEAR,
        buttons,
        score,
        0.75,
    )


def handle_overlay_event(event, overlay, sounds=None):
    """Handle keyboard (Arrow/WASD/Enter/Esc) and mouse input on a modal overlay.

    Space is intentionally ignored here because Space fires bullets during gameplay,
    and input_lock blocks stray clicks/presses right when a stage finishes.
    """
    if overlay.get("input_lock", 0.0) > 0.0:
        return None

    count = len(overlay["buttons"])

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE and overlay["mode"] == "pause":
            sound.play_sfx(sounds, "pause")
            return "resume"
        elif overlay["mode"] == "level_clear":
            # Winner Banner has primary NEXT button on top (0) and 2 buttons below (1, 2)
            old_sel = overlay["selected"]
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                if overlay["selected"] == 0:
                    overlay["selected"] = 1
                else:
                    overlay["selected"] = 0
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                if overlay["selected"] == 0:
                    overlay["selected"] = 1
                else:
                    overlay["selected"] = 0
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                if overlay["selected"] == 1:
                    overlay["selected"] = 2
                elif overlay["selected"] == 2:
                    overlay["selected"] = 1
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                if overlay["selected"] == 1:
                    overlay["selected"] = 2
                elif overlay["selected"] == 2:
                    overlay["selected"] = 1
            elif event.key == pygame.K_RETURN:
                sound.play_sfx(sounds, "menu_select")
                return overlay["buttons"][overlay["selected"]][1]
            if overlay["selected"] != old_sel:
                sound.play_sfx(sounds, "menu_move")
        else:
            old_sel = overlay["selected"]
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                overlay["selected"] = (overlay["selected"] - 1) % count
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                overlay["selected"] = (overlay["selected"] + 1) % count
            elif event.key == pygame.K_RETURN:
                sound.play_sfx(sounds, "menu_select")
                return overlay["buttons"][overlay["selected"]][1]
            if overlay["selected"] != old_sel:
                sound.play_sfx(sounds, "menu_move")

    elif event.type == pygame.MOUSEMOTION:
        old_sel = overlay["selected"]
        for idx in range(count):
            if overlay["button_rects"][idx].collidepoint(event.pos):
                overlay["selected"] = idx
                break
        if overlay["selected"] != old_sel:
            sound.play_sfx(sounds, "menu_move")

    elif event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1:
            for idx in range(count):
                if overlay["button_rects"][idx].collidepoint(event.pos):
                    overlay["selected"] = idx
                    sound.play_sfx(sounds, "menu_select")
                    return overlay["buttons"][idx][1]

    return None


def draw_pixel_banner_button(screen, rect, label, selected, accent_col):
    """Draw one crisp beveled pixel button inside the Winner Banner."""
    x = rect.left
    y = rect.top
    w = rect.width
    h = rect.height

    if selected:
        pygame.draw.rect(screen, settings.COLOR_BLACK, (x, y, w, h))
        pygame.draw.rect(screen, accent_col, (x + 2, y + 2, w - 4, h - 4))
        pygame.draw.rect(screen, (245, 248, 255), (x + 5, y + 5, w - 10, h - 10))
        pygame.draw.rect(screen, (215, 224, 248), (x + 5, y + h - 9, w - 10, 4))
        txt = render_pixel_text(label, 2, (16, 14, 30), None)
    else:
        pygame.draw.rect(screen, settings.COLOR_BLACK, (x, y, w, h))
        pygame.draw.rect(screen, (92, 108, 152), (x + 2, y + 2, w - 4, h - 4))
        pygame.draw.rect(screen, (34, 42, 66), (x + 4, y + 4, w - 8, h - 8))
        pygame.draw.rect(screen, (24, 30, 48), (x + 4, y + h - 8, w - 8, 4))
        txt = render_pixel_text(label, 2, (226, 234, 252))

    screen.blit(txt, txt.get_rect(center=(rect.centerx, rect.centery + 1)))


def draw_level_clear_banner(screen, overlay, overlay_assets):
    """Draw Design 2: Crowned Stone Crest + Folded 3-Star Victory Ribbon (no Stickman)."""
    screen.blit(get_dim_surface(), (0, 0))

    box = overlay["box_rect"]
    px = box.left
    py = box.top
    pw = box.width
    ph = box.height
    cx = settings.SCREEN_WIDTH // 2
    anim_t = overlay["anim_time"]
    cleared_lv = overlay["cleared_level"]
    lives = overlay["lives"]

    # Theme colors: Emerald-Gold for Levels 1-4, Royal Purple-Gold for Level 5 (Boss Unlock!)
    if cleared_lv == 5:
        rib_main = (112, 42, 186)
        rib_hi = (152, 74, 224)
        rib_shade = (76, 26, 134)
        tail_top = (94, 34, 158)
        tail_bot = (62, 20, 108)
        title_ext = (42, 18, 78)
        unlock_col = (232, 168, 255)
        btn_accent = (208, 132, 255)
    else:
        rib_main = (36, 152, 74)
        rib_hi = (58, 192, 98)
        rib_shade = (24, 110, 54)
        tail_top = (38, 125, 62)
        tail_bot = (24, 86, 42)
        title_ext = (16, 62, 30)
        unlock_col = (255, 224, 72)
        btn_accent = (255, 215, 68)

    gold_col = (255, 215, 68)

    # 1. Hard drop shadow & Dark-Stone Beveled Crest Frame + Corner Rivets
    screen.blit(overlay_assets["crest_shadow"], (px + 8, py + 8))
    pygame.draw.rect(screen, settings.COLOR_BLACK, (px, py, pw, ph))
    pygame.draw.rect(screen, gold_col, (px + 3, py + 3, pw - 6, ph - 6))
    pygame.draw.rect(screen, (24, 30, 50), (px + 7, py + 7, pw - 14, ph - 14))
    pygame.draw.rect(screen, (58, 72, 112), (px + 13, py + 13, pw - 26, ph - 26), 2)

    rivets = [
        (px + 18, py + 18),
        (px + pw - 24, py + 18),
        (px + 18, py + ph - 24),
        (px + pw - 24, py + ph - 24),
    ]
    for rx, ry in rivets:
        pygame.draw.rect(screen, gold_col, (rx, ry, 6, 6))

    # 2. Folded Pixel Victory Ribbon overhanging top edge of crest
    rib_w = 468
    rib_h = 66
    rib_x = cx - rib_w // 2
    rib_y = py - 34

    # Left swallow-tail
    ltx = rib_x - 42
    lty = rib_y + 18
    pygame.draw.rect(screen, settings.COLOR_BLACK, (ltx, lty, 48, 48))
    pygame.draw.rect(screen, tail_top, (ltx + 3, lty + 3, 42, 42))
    pygame.draw.rect(screen, tail_bot, (ltx + 3, lty + 33, 42, 12))
    pygame.draw.polygon(screen, (10, 12, 22), [(ltx, lty + 10), (ltx + 14, lty + 24), (ltx, lty + 38)])

    # Right swallow-tail
    rtx = rib_x + rib_w - 6
    rty = rib_y + 18
    pygame.draw.rect(screen, settings.COLOR_BLACK, (rtx, rty, 48, 48))
    pygame.draw.rect(screen, tail_top, (rtx + 3, rty + 3, 42, 42))
    pygame.draw.rect(screen, tail_bot, (rtx + 3, rty + 33, 42, 12))
    pygame.draw.polygon(screen, (10, 12, 22), [(rtx + 48, rty + 10), (rtx + 34, rty + 24), (rtx + 48, rty + 38)])

    # Main front ribbon plate
    pygame.draw.rect(screen, settings.COLOR_BLACK, (rib_x, rib_y, rib_w, rib_h))
    pygame.draw.rect(screen, gold_col, (rib_x + 3, rib_y + 3, rib_w - 6, rib_h - 6))
    pygame.draw.rect(screen, rib_main, (rib_x + 6, rib_y + 6, rib_w - 12, rib_h - 12))
    pygame.draw.rect(screen, rib_hi, (rib_x + 6, rib_y + 6, rib_w - 12, 12))
    pygame.draw.rect(screen, rib_shade, (rib_x + 6, rib_y + rib_h - 16, rib_w - 12, 10))

    # 3. Three Pixel Stars crowned above the ribbon (earned by remaining hearts: 1..3)
    star_y = rib_y - 40
    if lives >= 1:
        s1 = overlay_assets["star_full"]
    else:
        s1 = overlay_assets["star_empty"]
    if lives >= 2:
        s2 = overlay_assets["star_full_big"]
    else:
        s2 = overlay_assets["star_empty_big"]
    if lives >= 3:
        s3 = overlay_assets["star_full"]
    else:
        s3 = overlay_assets["star_empty"]

    screen.blit(s1, (cx - 70, star_y + 8))
    screen.blit(s2, (cx - 24, star_y - 2))
    screen.blit(s3, (cx + 34, star_y + 8))

    # 4. Chunky 3D Extruded "LEVEL X WINNER!" title inside the ribbon
    rib_title = render_3d_pixel_text(
        overlay["heading"], 4,
        (255, 254, 224), (255, 224, 84), (235, 162, 34), title_ext
    )
    screen.blit(rib_title, rib_title.get_rect(center=(cx, rib_y + rib_h // 2 + 2)))

    # 5. Inner Info Panel (Gold Trophy + Unlocked Status + Score + Hearts, NO Stickman!)
    inner = pygame.Rect(px + 28, py + 52, pw - 56, 118)
    pygame.draw.rect(screen, (16, 20, 36), inner)
    pygame.draw.rect(screen, (66, 82, 122), inner, 2)

    trophy_bob = int(math.sin(anim_t * 3.0) * 2)
    screen.blit(overlay_assets["trophy"], (inner.left + 64, inner.top + 26 + trophy_bob))

    info_x = inner.left + 162
    screen.blit(render_pixel_text(overlay["subtext"], 2, unlock_col), (info_x, inner.top + 18))
    screen.blit(render_pixel_text("SCORE:  " + str(overlay["score"]), 2, settings.COLOR_WHITE), (info_x, inner.top + 48))
    screen.blit(render_pixel_text("HEARTS:", 2, (185, 200, 232)), (info_x, inner.top + 78))

    for i in range(settings.PLAYER_MAX_LIVES):
        if i < lives:
            h_img = overlay_assets["heart_full"]
        else:
            h_img = overlay_assets["heart_empty"]
        screen.blit(h_img, (info_x + 96 + i * 32, inner.top + 71))

    # 6. Action Buttons (NEXT on top wide bar, LEVEL SELECT & MAIN MENU below) + bouncing arrows
    arrow_shift = int(math.sin(anim_t * 6.0) * 2)
    is_ready = (overlay.get("input_lock", 0.0) <= 0.0)
    for idx in range(len(overlay["buttons"])):
        label = overlay["buttons"][idx][0]
        btn_rect = overlay["button_rects"][idx]
        is_sel = is_ready and (idx == overlay["selected"])
        draw_pixel_banner_button(screen, btn_rect, label, is_sel, btn_accent)

        if is_sel:
            ay = btn_rect.centery - overlay_assets["arrow_right"].get_height() // 2
            if idx == 0:
                screen.blit(overlay_assets["arrow_right"], (btn_rect.left - 30 + arrow_shift, ay))
                screen.blit(overlay_assets["arrow_left"], (btn_rect.right + 8 - arrow_shift, ay))
            elif idx == 1:
                screen.blit(overlay_assets["arrow_right"], (btn_rect.left - 28 + arrow_shift, ay))
            else:
                screen.blit(overlay_assets["arrow_left"], (btn_rect.right + 6 - arrow_shift, ay))

    # 7. Twinkling Pixel Sparkles around the top ribbon & stars
    for dx, dy, col, sz, phase in BANNER_SPARKLES:
        if math.sin(anim_t * 4.5 + phase) > -0.35:
            sx = cx + dx
            sy = rib_y + dy
            pygame.draw.rect(screen, col, (sx - sz, sy, sz * 3, sz))
            pygame.draw.rect(screen, col, (sx, sy - sz, sz, sz * 3))
            pygame.draw.rect(screen, (255, 255, 255), (sx, sy, sz, sz))


def draw_overlay(screen, overlay, overlay_assets=None):
    """Draw the active pixelated modal overlay cleanly over the current gameplay frame."""
    if overlay["mode"] == "level_clear":
        if overlay_assets is None:
            overlay_assets = load_overlay_assets()
        draw_level_clear_banner(screen, overlay, overlay_assets)
        return

    screen.blit(get_dim_surface(), (0, 0))

    box = overlay["box_rect"]
    border_col = overlay["border_color"]

    # Hard pixel drop shadow and dark-stone modal frame
    pygame.draw.rect(screen, (8, 10, 18), box.move(6, 6))
    pygame.draw.rect(screen, (22, 27, 44), box)
    pygame.draw.rect(screen, border_col, box, 3)
    pygame.draw.rect(screen, (45, 56, 86), box.inflate(-10, -10), 2)

    # Heading and subtitle
    head_surf = render_pixel_text(overlay["heading"], 3, border_col)
    screen.blit(head_surf, head_surf.get_rect(centerx=box.centerx, top=box.top + 28))

    sub_surf = render_pixel_text(overlay["subtext"], 2, (185, 200, 232))
    screen.blit(sub_surf, sub_surf.get_rect(centerx=box.centerx, top=box.top + 70))

    # Optional score readout
    if overlay["score"] is not None:
        score_text = "SCORE: " + str(overlay["score"])
        score_surf = render_pixel_text(score_text, 2, settings.COLOR_TIMER_GOLD)
        screen.blit(score_surf, score_surf.get_rect(centerx=box.centerx, top=box.top + 112))

    # Pixelated buttons (light up once the brief input_lock grace timer clears)
    is_ready = (overlay.get("input_lock", 0.0) <= 0.0)
    for idx in range(len(overlay["buttons"])):
        label = overlay["buttons"][idx][0]
        btn_rect = overlay["button_rects"][idx]

        if is_ready and idx == overlay["selected"]:
            pygame.draw.rect(screen, (245, 248, 255), btn_rect)
            pygame.draw.rect(screen, (165, 105, 245), btn_rect, 3)
            txt = render_pixel_text(label, 2, (16, 14, 30), None)
        else:
            pygame.draw.rect(screen, (38, 46, 70), btn_rect)
            pygame.draw.rect(screen, (105, 122, 165), btn_rect, 2)
            txt = render_pixel_text(label, 2, (232, 238, 252))

        screen.blit(txt, txt.get_rect(center=btn_rect.center))
