# Project Context — Final Project: Build Your Own 2D Game (Pygame)

> **Source:** Extracted from `Final_Project_Timeline.pdf` (23 slides) and speaker notes from `Final_Project_Timeline.pptx`.
> **Purpose:** Canonical reference of all requirements, constraints, coding standards, architecture, grading criteria, and deliverables for developing our 2D Pygame project.

---

## 1. Project Overview

- **Goal:** Build a complete, playable 2D game from the Main Menu to the Final Boss Fight, with well-organized, readable, and explainable code.
- **Tech Stack:** **Python + `pygame` only** (Python standard library modules such as `os`, `math`, `random` are allowed; **no other third-party libraries**).
- **Game Scope:** Any 2D genre — platformer, top-down shooter, dungeon crawler, dodge/runner, puzzle/maze, space shooter, racing/chase, or an instructor-approved custom 2D idea.
- **Team Size:** Up to 4 members, each with a defined role.

---

## 2. Hard Rules & Constraints

1. **2D games only.**
2. **Python and `pygame` only** (+ Python standard library like `os`, `math`, `random`).
3. **Code Ownership & Explainability:** Every line must be written by the group, and **every member must be able to explain every line submitted**. Keep code simple, flat, clean, and well-commented.
4. **Asset Licensing:** Every image/sound/music asset must be either:
   - Original (created by the team), **or**
   - Sourced from **OpenGameArt** under **CC0**, **OGA-BY**, or **CC-BY**, with full attribution in `CREDITS.txt`.
5. **Core Before Extras:** Complete all 6 required features first; extra polish/features may be added only after the required parts work reliably.

---

## 3. Two-Week Timeline & Milestones

| Phase | Dates | Focus | Key Deliverable |
| :--- | :--- | :--- | :--- |
| **Week 1: Design & Plan** | **Nov 23 – Nov 27** | Form group, pick genre, design 5 levels & boss, sketch screens, plan folder & assets | **Design Document** (due **Fri, Nov 27**) |
| **Week 2: Build & Analyze** | **Nov 30 – Dec 4** | Build menu, level lock, Levels 1–5, boss; instructor code analysis & fixes | **Friday Progress Report** with completion % (due **Fri, Dec 4**) |
| **Submission Week** | **Dec 8 – Dec 13** | Feature freeze → bug fixes & peer playtest → polish → clean-copy ZIP test & record video → buffer day → submit | **Final Submission** of all outputs (due **Sun, Dec 13**) |

### Week 2 Build Targets (Nov 30 – Dec 4)
1. Main menu (`Start`, `Level Select`, `Quit`) working → instructor checks project structure.
2. Level select with lock rule + Level 1 playable → self-check against Code Analysis Checklist.
3. Levels 2 & 3 playable → instructor code analysis session.
4. Levels 4 & 5 playable + boss fight started → fix issues found in code analysis.
5. Boss fight working as far as possible → submit Friday Progress Report (%).

---

## 4. Required Features (6 Core Pillars)

1. **Main Menu**
   - Options: **Start**, **Level Select**, and **Quit**.
   - Must work with **arrow keys and Enter**.
2. **Level Select with Lock Rule**
   - Level 1 starts unlocked; Levels 2–5 and Boss start locked.
   - Locked levels appear **grey** and **cannot be selected** until the preceding level is finished.
   - Boss unlocks **only after Level 5 is finished**.
   - Progress persists in memory while the game runs (survives returning to the menu).
3. **Five Progressive Levels**
   - Levels 1 through 5; each level is harder than the last and introduces **one new mechanic**.
   - Every level has a clear goal (e.g., reach exit, collect items, or survive a timer).
   - Built with a **reusable level engine** (`level.py`) where Levels 1–5 differ by data/configuration rather than copy-pasted code.
4. **Final Boss Fight**
   - Opens **only after Level 5** is completed.
   - Has **at least two phases** (3-phase pattern recommended below).
   - Displays a **visible health bar** drawn with `pygame.draw.rect` that shrinks as the boss takes damage.
   - Must be playtested and beatable.
5. **Pause, Game Over, and Victory Screens**
   - **Pause:** Pressing `Esc` during gameplay pauses the game; **Resume** returns the player to the exact same spot.
   - **Game Over:** Losing all lives opens Game Over with **Retry** and **Main Menu** options.
   - **Victory:** Defeating the final boss opens Victory, then returns to the Main Menu so players can replay any unlocked level.
6. **Assets and Credits**
   - Original art or OpenGameArt assets (CC0 / OGA-BY / CC-BY).
   - Complete `CREDITS.txt` listing every image/audio asset, author, source link, and license.

### Screen & State Flow

```
Main Menu ──► Level Select ──► Level 1 ──► Level 2 ──► Level 3
   ▲                                                      │
   │                                                      ▼
Victory ◄── Boss Fight ◄── Level 5 ◄────────────────── Level 4

During any Level or Boss Fight:
  - Press Esc        ──► Pause (Resume returns to exact spot / Main Menu)
  - Lose all lives   ──► Game Over (Retry / Main Menu)
  - Defeat Boss      ──► Victory ──► Main Menu (progress kept)
```

### Required Level Lock Rule (Reference Specification)

```python
unlocked = [True, False, False, False, False]  # Level n is at index n - 1
boss_unlocked = False

def finish_level(n):  # n = 1 to 5
    global boss_unlocked
    if n < 5:
        unlocked[n] = True       # unlock next level
    else:
        boss_unlocked = True     # unlock boss after Level 5

def can_select(n):
    return unlocked[n - 1]       # False = locked (render grey, block selection)
```

### Recommended 3-Phase Boss Design Model

| Phase | Boss HP Range | Behavior & Feedback |
| :--- | :--- | :--- |
| **Phase 1** | 100% – 66% | One slow, readable attack pattern so the player learns the rhythm. |
| **Phase 2** | 66% – 33% | Faster attacks, a second attack pattern added, and boss changes color. |
| **Phase 3** | 33% – 0% | All patterns combined with shorter gaps; boss flashes when hit to confirm damage. |

---

## 5. Required Course Skills & Instructor Code Analysis Checklist

### Course Skills to Demonstrate
- **Lesson 1 — Setup & Drawing:** Window, game loop, colors, shapes (`pygame.draw.*`), functions → *main menu buttons, boss health bar, lives display*.
- **Lesson 2 — Control:** Held keys (`pygame.key.get_pressed()`), one-time key events (`KEYDOWN`), delta time (`dt`), speed, screen boundary clamping → *player movement, jump/shoot, pause key, menu navigation*.
- **Lesson 3 — Textures & Assets:** `os.path` paths, image loading with `convert()` / `convert_alpha()`, `blit`, tiled backgrounds, sprite sheets, `flip`, `scale`, `rotate` → *tiled backgrounds, walking/action animation, enemies, collectibles, boss art*.

### Code Analysis Checklist (6 Criteria Checked by Instructor)
1. **Structure:** One file per screen/responsibility, reusable functions, **no copy-pasted code**.
2. **Game Loop:** `Events → Update → Draw → Flip` run in order; movement and timers use **`dt`**.
3. **Controls:** Held keys move the player, one-time `KEYDOWN` events handle pause/menu/triggers, and screen boundaries work.
4. **Assets:** Images load **once before the loop** (never inside the game loop), paths use `os.path`, and `convert()` / `convert_alpha()` is used properly.
5. **Level Logic:** Lock rule works from a fresh start and after completing levels, progress persists while running, and the boss opens only after Level 5.
6. **Readability:** Clear variable/function names, helpful comments, no dead code, and a complete `CREDITS.txt`.

---

## 6. Recommended Project Folder Structure

Keep the layout flat and simple (one file per screen/module):

```text
my_game/
├── main.py          # Entry point: window setup, main loop, screen state switching
├── settings.py      # Shared constants: screen dimensions, FPS, colors, speeds
├── menu.py          # Main menu and level select (with lock visuals & logic)
├── level.py         # Reusable level engine + level data for Levels 1 to 5
├── boss.py          # Final boss fight (multi-phase + health bar)
├── screens.py       # Pause, Game Over, and Victory screens
├── assets/          # PNG sprites/tiles, audio, and CREDITS.txt
│   └── CREDITS.txt  # Author, link, and license for every asset
└── README.md        # Title, genre, how to run, controls, and level list
```

*(Note: Verify during packaging whether `CREDITS.txt` should be in `assets/` or also mirrored at the root of the ZIP so it is unmistakably visible.)*

---

## 7. Progress Weights & Grading Rubric

### Week 2 Progress Measurement (100%)
| Feature | Weight | Completion Criterion |
| :--- | :---: | :--- |
| Main menu (`Start`, `Level Select`, `Quit`) | 10% | Every button responds to arrow keys + Enter |
| Level select with lock rule | 10% | Locked levels appear grey and cannot be chosen |
| Levels 1 to 5 | 40% | 8% per level, playable from start to exit |
| Final boss fight | 15% | All phases and health bar work |
| Pause, Game Over, and Victory | 10% | Each screen appears at the right time |
| Assets, credits, and polish | 10% | Art and sound are licensed and credited |
| Code organization and README | 5% | Files are organized and README is complete |

### Suggested Final Grading Rubric (100 Points)
| Criteria | Points | Full-Points Standard |
| :--- | :---: | :--- |
| Playable game and features | 30 | Menu, 5 levels, and boss run start-to-victory without crashes |
| Level lock and progression | 15 | Locked levels cannot be chosen; progress is kept |
| Lesson skills applied | 15 | Shapes, held-key movement with `dt`, images, and animation all used |
| Code quality | 15 | Files organized, functions reused, no copy-paste code |
| Creativity and polish | 10 | Original theme, art, feedback, and sound make the game engaging |
| Documentation and credits | 10 | `README.md` and `CREDITS.txt` are complete and accurate |
| Video demonstration | 5 | Shows every required feature in 3 to 5 minutes |

---

## 8. Deliverables Checklist

### A. Design Document (Due Fri, Nov 27 — updated for Final Submission)
- **Game Concept:** Title, genre, one-sentence pitch, core loop (every few seconds), optional story/theme (1 paragraph), controls map, win & lose conditions per level.
- **Technical Plan:** 5-level progression table (theme + new mechanic), boss design (phases, attacks, HP), screen list & game-flow diagram, folder structure & file list, asset list (OpenGameArt links & licenses), risks & fallback plans.

### B. Friday Progress Report (Due Fri, Dec 4)
- Group number & name, Date, Progress % (from Section 7 table), Completed features & weights, Features in progress, Known bugs & blockers, Plan for submission week, Member contributions (`name: task`).

### C. Final Submission (Due Sun, Dec 13)
- **Required:**
  1. Single **ZIP** of the project folder (all `.py` files, `assets/`, `CREDITS.txt`) — **clean-copy tested** in a fresh folder to verify all relative `os.path` assets load.
  2. **`README.md`** (title, genre, how to run, controls, level list).
  3. **Video Demonstration** (3–5 min, MP4 1080p, narration or captions with each member explaining their part, licensed audio):
     - Title screen & main menu (`Start`, `Level Select`, `Quit`)
     - Level select demonstrating a locked level cannot be chosen
     - Short clip of each Level 1–5 highlighting its new mechanic
     - Final boss fight showing phases and health bar
     - Pause (`Esc`), Game Over, and Victory screens
     - Credits (`CREDITS.txt` or in-game credits)
  4. Updated **Design Document**.
  5. **Progress Report** (Dec 4) + final **Asset Register**.
  6. **Live Demo** (~5 min): menu, a locked level, and the boss fight.
- **Recommended:**
  - Screenshots of menu, a level, and the boss fight.
  - Short reflection per member (what they built & learned).
  - List of known bugs & future improvements.

---

## 9. Suggested Team Roles

- **Lead Programmer:** Game loop, screen states, `main.py`, `settings.py`, `screens.py`.
- **Level Designer:** Five progressive levels (`level.py`), level lock rule, and final boss (`boss.py`).
- **Artist & Asset Manager:** Images, sprite sheets, animations, audio, and `CREDITS.txt`.
- **QA & Documentation Lead:** Playtesting, bug tracking, `README.md`, Design Document, and Progress Report.

---

## 10. Locked Decisions & Open Design Items

### Decided & Implemented
- [x] **Game Title & Tagline:** **"Ugly Bastards"** — *"Let's kill every ugliness in the world."*
- [x] **Genre:** **2D Top-Down Shooter** (4-directional movement: up, down, left, right + shooting with collectible bullet power-ups).
- [x] **Landing Page Design (Locked):** **Design 3 — Pixelated Midnight Pier** (`assets/landing_concepts/design_3_pixelated.png`) featuring Minecraft-style blocky pixel font, pixelated Aseprite buttons/panel (`assets/ui/`), ugly aliens + Purple Boss (no stickman on landing), and strictly **2 buttons only**: **`PLAY`** and **`CONTROLS`**.
- [x] **Terrain Selection Screen:** Clicking **`PLAY`** routes to **`SELECT TERRAIN`** (`assets/landing_concepts/terrain_selection_concept.png`) with **3 pixelated swamp terrain choice cards** (`SUNKEN BAYOU`, `TOXIC MARSH`, `MIDNIGHT FEN`), Aseprite card frames (`assets/ui/card_*.png`), and a **`< BACK`** button.
- [x] **Art Direction & Local Aseprite Assets (Generated!):**
  - **Tool:** Local Aseprite (`C:\Users\Admin\aseprite\build\bin\aseprite.exe`), editable `.aseprite` sources in `assets/aseprite/`, single front views in `assets/front_views/`, uniform-grid spritesheets + JSON metadata in `assets/spritesheets/`, and `assets/CREDITS.txt`.
  - **Player (`stickman`, Black & White, 32×32):** `stickman_sheet.png` (`128×256`, 8 rows × 4 cols: `walk_down`, `walk_up`, `walk_left`, `walk_right`, `shoot_down`, `shoot_up`, `shoot_left`, `shoot_right`) + `stickman_front.png`.
  - **Bullets (`bullets`, Black & White, 16×16):** `bullets_sheet.png` (`64×80`, 5 rows × 4 cols: `normal`, `rapid`, `spread`, `laser`, `heavy`) + individual front views; matching collectible B&W badges in `powerups_sheet.png` (`rapid`, `spread`, `laser`, `heavy`, `life`).
  - **Ugly Alien Enemies (Difficulty Color-Coded, 32×32, 128×96 sheets: `move` / `attack` / `hurt_death`):**
    - Level 1 (Easy — Green): `alien_lv1_green` ("Gloop-Eye Grunter")
    - Level 2 (Easy+ — Green): `alien_lv2_green` ("Bloat-Bug Spitter")
    - Level 3 (Normal — Yellow): `alien_lv3_yellow` ("Screech-Maw Stalker")
    - Level 4 (Normal+ — Yellow): `alien_lv4_yellow` ("Brain-Lump Crawler")
    - Level 5 (Harder — Red): `alien_lv5_red` ("Gore-Horn Ravager")
    - Enemy Projectiles (`enemy_bullets_sheet.png`, `64×64`: green, yellow, red, purple)
  - **Final Boss (`boss_purple`, Purple Ugly Alien Overlord, 64×64):** `boss_purple_sheet.png` (`256×384`, 6 rows × 4 cols: `phase1_move`, `phase1_attack`, `phase2_move` magenta shift, `phase2_attack`, `phase3_move` overcharged violet, `hit_and_defeat` white hit-flash & explosion) + 3 phase front views.
- [x] **Environment Setup:** Verified on this machine — **Python 3.12.10** + **pygame 2.6.1** (SDL 2.28.4) + local **Aseprite**.

### Locked Gameplay Mechanics (Timer Survival + Mixed Alien Waves)
- [x] **Timer Rules (Displayed in Seconds):**
  - Level 1 starts at **60s** (1 minute).
  - Each next level adds **+10s**: **Lv1 = 60s**, **Lv2 = 70s**, **Lv3 = 80s**, **Lv4 = 90s**, **Lv5 = 100s**.
  - **Final Boss exception:** **120s** (2 minutes) to defeat Overlord Grotesqua before time runs out!
- [x] **Edge-Entry Spawning & Wipeout Win Condition (Levels 1–5):**
  - While the seconds timer is counting down (`> 0s`), ugly aliens spawn just outside the 4 edges of the swamp terrain (left, right, top, bottom — with no spawn ring indicator) and march smoothly into the arena.
  - Once the timer reaches `0s`, spawning stops and the player must **kill every last remaining alien** on screen to clear the level and unlock the next one.
- [x] **Progressive Mixed Enemy Pools:** Earlier enemies remain present in higher levels, creating an escalating mix:
  - **Lv1 (60s):** Green Lv1 (`Gloop-Eye`)
  - **Lv2 (70s):** Lv1 + Lv2 Green (`Bloat-Bug Spitter`) + solid cover obstacles
  - **Lv3 (80s):** Lv1–2 Green + Lv3 Yellow (`Screech-Maw Stalker`) + bog slow pools
  - **Lv4 (90s):** Lv1–2 Green + Lv3–4 Yellow (`Brain-Lump Crawler`) + timed toxic bog hazards
  - **Lv5 (100s):** **ALL 5 aliens mixed** (Lv1–2 Green + Lv3–4 Yellow + Lv5 Red `Gore-Horn Ravager`)
  - **Final Boss (120s):** Purple `Overlord Grotesqua` (3 phases + white hit flash + `pygame.draw.rect` HP bar) + mixed minions!

### Remaining Design Decisions (TBD Before Coding)
- [ ] **Group Size & Roles:** Solo or group (up to 4)? Who owns which role?
- [ ] **Controls Mapping:** *(e.g., WASD / Arrow keys to move, Space to shoot, Esc to pause)*
- [ ] **5-Level Mechanics & Progression:** *(New mechanic introduced in each of Levels 1–5 + swamp tileset progression)*
- [ ] **Audio / SFX & Music:** *(Optional CC0 / OpenGameArt sounds or generated retro WAVs logged in `CREDITS.txt`)*
