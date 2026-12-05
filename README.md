# Ugly Bozos

> *"Let's kill every ugliness in the world."*

**Ugly Bozos** is a 2D top-down pixel-art swamp shooter built with **Python** and **Pygame** only (+ Python standard library `os`, `math`, and `random`). You play as a nimble Black & White Stickman surviving escalating waves of color-coded ugly aliens across 5 progressive levels before facing the 3-phase Final Boss, **Overlord Grotesqua**.

![Landing Page](assets/previews/landing.png)

---

## Gameplay Preview

Survive the countdown timer (`60 s` to `100 s`) as mixed waves of ugly aliens march in from outside all four terrain edges, collect Black & White weapon upgrades, and wipe out every last alien when `CLEAR ALL!` triggers.

| Level 5 Mixed-Wave Action | Level Clear — 3-Star Winner Banner |
| :---: | :---: |
| ![Gameplay Preview](assets/previews/gameplay.png) | ![Winner Banner](assets/previews/winner_banner.png) |

### Final Boss — Overlord Grotesqua (`120 s` • 3 Phases)

Unlockable only after clearing Level 5, Overlord Grotesqua sweeps across the arena with shifting phase colors, white hit-flashes, a `pygame.draw.rect` phase-notched health bar, radial void-orb patterns, and edge-entering alien minions.

![Final Boss Fight](assets/previews/boss_fight.png)

---

## Game Design & UI Showcase

All sprites, seamless swamp tilesets, and pixelated UI elements are **100% original pixel art** created in local Aseprite using a cohesive **Pixelated Midnight Pier** theme:

- **High-Contrast Visual Clarity:** A crisp Black & White Stickman and B&W weapon projectiles stand out unmistakably against atmospheric dark swamp terrains and brightly color-coded aliens (**Green** Easy → **Yellow** Normal → **Red** Harder → **Purple** Final Boss).
- **3 Selectable Swamp Biomes:** Choose between **Sunken Bayou**, **Toxic Marsh**, or **Midnight Fen** before battle — each renders a custom 6-tile seamless `15×9` arena with animated rippling water.
- **6 Collectible B&W Power-Ups:** Drop randomly from defeated aliens — **Rapid** (twin darts), **Spread** (3-way stars), **Laser** (piercing beam), **Heavy** (4-damage mega orb), **+1 Life** hearts, and **Shield** (`7 s` protective energy dome making Stickman completely immune to all enemy hits, bullets, boss attacks, and toxic bogs!).
- **Level Lock Progression:** Only Level 1 starts unlocked; clearing each level unlocks the next stage and triggers the crowned 3-star Winner Banner (with a `0.75 s` input grace delay and disabled `Space` confirm so shot-spam never skips it).
- **Spooky-Goofy Meme Swamp Soundtrack & SFX:** 100% original retro `.wav` audio — an ordered 3-track spooky stereo menu playlist (*Cursed Swamp Music Box* → *Midnight Cathedral* → *Phantom Bayou*), looping Levels 1–5 & Boss tracks, distinct weapon sounds for all 5 upgrades, goofy alien squelch-pops, victory fanfares, and a comical sad-trombone Game Over sting (press `M` anytime to mute/unmute).

| Controls & Sprite Guide | Terrain Selection | Level Select (Lock Rule) |
| :---: | :---: | :---: |
| ![Controls](assets/previews/controls.png) | ![Terrain Select](assets/previews/terrain_select.png) | ![Level Select](assets/previews/level_select.png) |

---

## How to Run

### Requirements
- **Python 3.10+**
- **Pygame** (`pygame 2.x`)

### Launch Steps
```bash
pip install pygame
python main.py
```

All asset paths use `os.path.join` relative to `settings.py`, so the game runs cleanly from any folder.

---

## Controls

| Action | Keys / Mouse |
| :--- | :--- |
| **Move (4 Directions)** | `W A S D` or `Arrow Keys` |
| **Shoot** | Hold or Tap `Space` |
| **Pause / Resume** | `Esc` |
| **Mute / Unmute Audio** | `M` |
| **Menu Navigation** | `Arrow Keys` / `W A S D` or Mouse Hover |
| **Confirm / Select** | `Enter` or Left Mouse Click |
| **Go Back** | `Esc` / `Backspace` or `< BACK` button |

---

## Levels & Progression

Earlier alien types stay in the spawn pool on higher stages, creating a progressively harder mix:

| Stage | Timer | Alien Mix | New Mechanic Introduced |
| :--- | :---: | :--- | :--- |
| **Level 1** | `60 s` | Green Lv1 | Open swamp arena; learn 4-dir movement, shooting, and power-ups |
| **Level 2** | `70 s` | Lv1 + Lv2 Green | Solid cover obstacles + ranged acid-spitting aliens |
| **Level 3** | `80 s` | Lv1–2 + Lv3 Yellow | Slow swamp bog pools + fast sideways-strafing stalkers |
| **Level 4** | `90 s` | Lv1–3 + Lv4 Yellow | Timed erupting toxic bogs (`6 s` cycle) + dual-shot crawlers |
| **Level 5** | `100 s` | All 5 Tiers (Lv1–5) | Armored Red brutes (`6 HP`) mixed with all earlier aliens + toxic bogs |
| **Final Boss** | `120 s` | Overlord + Minions | 3-phase Purple Boss (`90 HP`), color shifts, void rings, and Boss HP bar |

---

## Project Structure

Written in flat, beginner-friendly procedural Python (functions, lists, and dictionaries — no classes, lambdas, or decorators):

```text
computer_graph/
├── main.py                                # Entry point, Events -> Update (dt) -> Draw -> Flip loop
├── settings.py                            # Shared sizes, colors, weapon stats, timers, os.path dirs
├── menu.py                                # Landing, Controls, Terrain & Level Select + lock rule
├── level.py                               # Reusable data-driven Lv 1-5 engine & shared helpers
├── boss.py                                # 3-phase Final Boss fight (reuses level.py helpers)
├── screens.py                             # Pause, Winner Banner, Game Over, Victory + 5x7 font
├── sound.py                               # Spooky-Goofy BGM loops, SFX loader & M-key mute
├── Ugly_Bozos_Implementation_Guide.pdf    # Full 8-page architecture & code walkthrough guide
└── assets/
    ├── CREDITS.txt                        # Full asset register & license attribution
    ├── audio/                             # 26 original Spooky-Goofy BGM & SFX .wav files
    ├── aseprite/                          # Editable .aseprite source files
    ├── spritesheets/                      # Uniform-grid animation sheets (.png + .json)
    ├── front_views/                       # Single character/bullet/enemy front sprites
    ├── tiles_concepts/                    # 32x32 seamless swamp terrain tilesets
    ├── ui/                                # Pixel titles, buttons, cards, trophy, stars & icons
    └── previews/                          # Gameplay & UI screenshots used in this README
```

---

## Credits & Documentation

- **Artwork & Licenses:** See [`assets/CREDITS.txt`](assets/CREDITS.txt) for the complete register of original Aseprite sprites, tilesets, and UI assets.
- **Technical Walkthrough:** See [`Ugly_Bozos_Implementation_Guide.pdf`](Ugly_Bozos_Implementation_Guide.pdf) for a page-by-page explanation of every file, function, and data structure.
