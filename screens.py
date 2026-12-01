# screens.py
# Pixelated Pause, Level Clear, Game Over, and Victory overlays for "Ugly Bastards",
# plus a simple shared blocky pixel-text helper used by the HUD and modals.

import pygame
import settings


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


def create_overlay_state(mode, heading, subtext, border_color, buttons, score=None):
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
        "pause", "PAUSED", "ESC TO RESUME", (195, 220, 255), buttons, None
    )


def create_game_over_overlay(reason_text, score):
    """Game Over modal with Retry and Main Menu (PDF Slide 10)."""
    buttons = [
        ("RETRY", "restart"),
        ("MAIN MENU", "landing"),
    ]
    return create_overlay_state(
        "game_over", "GAME OVER", reason_text, settings.COLOR_HARDER, buttons, score
    )


def create_level_clear_overlay(cleared_level, score):
    """Level Clear modal unlocking the next level or Final Boss."""
    if cleared_level < 5:
        next_label = "NEXT LEVEL"
        sub = "LEVEL " + str(cleared_level + 1) + " UNLOCKED!"
    else:
        next_label = "FINAL BOSS"
        sub = "BOSS UNLOCKED!"

    buttons = [
        (next_label, "next_stage"),
        ("LEVEL SELECT", "level_select"),
        ("MAIN MENU", "landing"),
    ]
    return create_overlay_state(
        "level_clear",
        "LEVEL " + str(cleared_level) + " CLEAR!",
        sub,
        settings.COLOR_EASY,
        buttons,
        score,
    )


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
    )


def handle_overlay_event(event, overlay):
    """Handle keyboard (Up/Down/Enter/Esc) and mouse input on a modal overlay."""
    count = len(overlay["buttons"])

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE and overlay["mode"] == "pause":
            return "resume"
        elif event.key == pygame.K_UP or event.key == pygame.K_w:
            overlay["selected"] = (overlay["selected"] - 1) % count
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            overlay["selected"] = (overlay["selected"] + 1) % count
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            return overlay["buttons"][overlay["selected"]][1]

    elif event.type == pygame.MOUSEMOTION:
        for idx in range(count):
            if overlay["button_rects"][idx].collidepoint(event.pos):
                overlay["selected"] = idx
                break

    elif event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1:
            for idx in range(count):
                if overlay["button_rects"][idx].collidepoint(event.pos):
                    overlay["selected"] = idx
                    return overlay["buttons"][idx][1]

    return None


def draw_overlay(screen, overlay):
    """Draw the pixelated modal box cleanly over the current gameplay frame."""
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

    # Pixelated buttons
    for idx in range(len(overlay["buttons"])):
        label = overlay["buttons"][idx][0]
        btn_rect = overlay["button_rects"][idx]

        if idx == overlay["selected"]:
            pygame.draw.rect(screen, (245, 248, 255), btn_rect)
            pygame.draw.rect(screen, (165, 105, 245), btn_rect, 3)
            txt = render_pixel_text(label, 2, (16, 14, 30), None)
        else:
            pygame.draw.rect(screen, (38, 46, 70), btn_rect)
            pygame.draw.rect(screen, (105, 122, 165), btn_rect, 2)
            txt = render_pixel_text(label, 2, (232, 238, 252))

        screen.blit(txt, txt.get_rect(center=btn_rect.center))
