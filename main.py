# main.py
# Entry point for "Ugly Bozos".
# Loads all assets once before the loop and switches cleanly between all game screens:
# Landing Page -> Controls / Character Select -> Terrain Select -> Level Select -> Levels 1-5 -> Final Boss -> Victory.

import pygame
import settings
import menu
import level
import boss
import screens
import sound


def main():
    pygame.init()
    screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    pygame.display.set_caption(settings.GAME_TITLE)
    clock = pygame.time.Clock()

    # Load ALL menu, gameplay, overlay, and audio assets ONCE before the game loop (Lesson 3)
    sound.init_audio()
    sounds = sound.load_sounds()
    menu_assets = menu.load_landing_assets()
    game_assets = level.load_gameplay_assets()
    overlay_assets = screens.load_overlay_assets()
    menu_state = menu.create_landing_state(menu_assets)

    sound.play_music("menu")

    current_screen = "landing"
    active_stage = "play_level"   # remembers whether an overlay sits over level or boss
    level_state = None
    boss_state = None
    overlay = None
    running = True

    # Main game loop: Events -> Update (with dt) -> Draw -> Flip
    while running:
        dt = clock.tick(settings.FPS) / 1000.0
        if dt > 0.05:
            dt = 0.05  # clamp huge frame spikes if the window is dragged

        # 1. EVENTS
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                # Global M-key mute toggle for easy presentation / classroom demos
                sound.toggle_mute()

            elif current_screen == "landing":
                next_screen = menu.handle_landing_event(event, menu_state, sounds)
                if next_screen is not None:
                    current_screen = next_screen

            elif current_screen == "controls":
                next_screen = menu.handle_controls_event(event, menu_state, sounds)
                if next_screen is not None:
                    current_screen = next_screen

            elif current_screen == "character_select":
                next_screen = menu.handle_character_event(event, menu_state, sounds)
                if next_screen is not None:
                    current_screen = next_screen

            elif current_screen == "terrain_select":
                next_screen = menu.handle_terrain_event(event, menu_state, sounds)
                if next_screen is not None:
                    current_screen = next_screen

            elif current_screen == "level_select":
                next_screen = menu.handle_level_select_event(event, menu_state, sounds)
                if next_screen == "terrain_select":
                    current_screen = "terrain_select"
                elif next_screen == "play_level":
                    level_state = level.create_level_state(
                        menu_state["chosen_level"],
                        menu_state["chosen_terrain"],
                        menu_state["chosen_hero"],
                    )
                    active_stage = "play_level"
                    current_screen = "play_level"
                    sound.play_music("level")
                elif next_screen == "play_boss":
                    boss_state = boss.create_boss_state(
                        menu_state["chosen_terrain"], 0, menu_state["chosen_hero"]
                    )
                    active_stage = "play_boss"
                    current_screen = "play_boss"
                    sound.play_music("boss")

            elif current_screen == "play_level" or current_screen == "play_boss":
                # Pressing ESC pauses the game at the exact spot (PDF Slide 3 & 10)
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    active_stage = current_screen
                    overlay = screens.create_pause_overlay()
                    current_screen = "overlay"
                    sound.play_sfx(sounds, "pause")

            elif current_screen == "overlay":
                action = screens.handle_overlay_event(event, overlay, sounds)
                if action == "resume":
                    current_screen = active_stage
                elif action == "restart":
                    if active_stage == "play_level":
                        level_state = level.create_level_state(
                            menu_state["chosen_level"],
                            menu_state["chosen_terrain"],
                            menu_state["chosen_hero"],
                        )
                        sound.play_music("level")
                    else:
                        boss_state = boss.create_boss_state(
                            menu_state["chosen_terrain"], 0, menu_state["chosen_hero"]
                        )
                        sound.play_music("boss")
                    current_screen = active_stage
                elif action == "next_stage":
                    if menu_state["chosen_level"] < 5:
                        menu_state["chosen_level"] = menu_state["chosen_level"] + 1
                        menu_state["level_index"] = menu_state["chosen_level"] - 1
                        level_state = level.create_level_state(
                            menu_state["chosen_level"],
                            menu_state["chosen_terrain"],
                            menu_state["chosen_hero"],
                        )
                        active_stage = "play_level"
                        current_screen = "play_level"
                        sound.play_music("level")
                    else:
                        menu_state["chosen_level"] = 6
                        menu_state["level_index"] = 5
                        carry_score = 0
                        if level_state is not None:
                            carry_score = level_state["score"]
                        boss_state = boss.create_boss_state(
                            menu_state["chosen_terrain"],
                            carry_score,
                            menu_state["chosen_hero"],
                        )
                        active_stage = "play_boss"
                        current_screen = "play_boss"
                        sound.play_music("boss")
                elif action == "level_select":
                    current_screen = "level_select"
                    sound.play_music("menu")
                elif action == "landing":
                    current_screen = "landing"
                    sound.play_music("menu")

        # 2. UPDATE
        sound.update_music()

        if (
            current_screen == "landing"
            or current_screen == "controls"
            or current_screen == "character_select"
            or current_screen == "terrain_select"
            or current_screen == "level_select"
        ):
            menu.update_landing(dt, menu_state)

        elif current_screen == "play_level":
            result = level.update_level(dt, level_state, sounds)
            if result == "game_over":
                active_stage = "play_level"
                overlay = screens.create_game_over_overlay("ALL LIVES LOST", level_state["score"])
                current_screen = "overlay"
                sound.stop_music()
                sound.play_sfx(sounds, "game_over")
            elif result == "level_clear":
                cleared = level_state["level_num"]
                menu.finish_level(cleared)
                active_stage = "play_level"
                overlay = screens.create_level_clear_overlay(
                    cleared, level_state["score"], level_state["player"]["lives"]
                )
                current_screen = "overlay"
                sound.stop_music()
                sound.play_sfx(sounds, "level_win")

        elif current_screen == "play_boss":
            result = boss.update_boss_fight(dt, boss_state, sounds)
            if result == "game_over":
                active_stage = "play_boss"
                overlay = screens.create_game_over_overlay(boss_state["lose_reason"], boss_state["score"])
                current_screen = "overlay"
                sound.stop_music()
                sound.play_sfx(sounds, "game_over")
            elif result == "victory":
                active_stage = "play_boss"
                overlay = screens.create_victory_overlay(boss_state["score"])
                current_screen = "overlay"
                sound.stop_music()
                sound.play_sfx(sounds, "victory")

        elif current_screen == "overlay":
            screens.update_overlay(dt, overlay)

        # 3. DRAW
        if current_screen == "landing":
            menu.draw_landing(screen, menu_assets, menu_state)
        elif current_screen == "controls":
            menu.draw_controls(screen, menu_assets, menu_state)
        elif current_screen == "character_select":
            menu.draw_character_select(screen, menu_assets, menu_state)
        elif current_screen == "terrain_select":
            menu.draw_terrain_select(screen, menu_assets, menu_state)
        elif current_screen == "level_select":
            menu.draw_level_select(screen, menu_assets, menu_state)
        elif current_screen == "play_level":
            level.draw_level(screen, game_assets, level_state)
        elif current_screen == "play_boss":
            boss.draw_boss_fight(screen, game_assets, boss_state)
        elif current_screen == "overlay":
            # Keep the paused/finished arena visible behind the modal overlay
            if active_stage == "play_level" and level_state is not None:
                level.draw_level(screen, game_assets, level_state)
            elif active_stage == "play_boss" and boss_state is not None:
                boss.draw_boss_fight(screen, game_assets, boss_state)
            screens.draw_overlay(screen, overlay, overlay_assets)

        # Show a tiny muted badge in bottom-right only while audio is muted (M key)
        if sound.is_muted():
            mute_rect = pygame.Rect(settings.SCREEN_WIDTH - 132, settings.SCREEN_HEIGHT - 30, 122, 22)
            pygame.draw.rect(screen, (14, 18, 32), mute_rect)
            pygame.draw.rect(screen, (255, 96, 96), mute_rect, 2)
            mute_txt = screens.render_pixel_text("MUTED - M", 2, (255, 145, 145))
            screen.blit(mute_txt, mute_txt.get_rect(center=mute_rect.center))

        # 4. FLIP
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
