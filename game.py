import pygame
import math
import random
import sys

# ── Constants ────────────────────────────────────────────────────────────────
WIDTH, HEIGHT     = 700, 820
FPS               = 60

TARGET_RADIUS     = 30

# The top of the playable area (below the UI: title, subtitle, score, timer bar)
PLAY_AREA_TOP     = 230

ARENA_CX          = WIDTH  // 2
ARENA_CY          = HEIGHT // 2 + 60  # used only for overlay centres on start/gameover

# Timer mechanic
TIMER_START_MS    = 3000         # 3 seconds
TIMER_DECREMENT   = 20           # ms reduction per correct click

# Animation durations (ms)
SPAWN_ANIM_MS     = 250          # one-shot spawn pulse
EXPLODE_MS        = 250          # fragment fade-out duration

# Colours
BG               = (13,  13,  26)
TARGET_IDLE      = (42,  42,  68)
TARGET_BORDER    = (64,  64, 102)
TARGET_ACTIVE    = (0,  255, 204)
TARGET_WRONG     = (255, 51,  85)
TEXT_MAIN        = (200, 184, 255)
TEXT_DIM         = (120, 120, 170)
TEXT_SCORE       = (0,  255, 204)
BUTTON_A         = (124, 92, 252)
BUTTON_B         = (0,  212, 170)

# Game states
STATE_START      = "start"
STATE_PLAYING    = "playing"
STATE_GAMEOVER   = "gameover"

# Difficulty settings
DIFFICULTY_EASY   = "easy"
DIFFICULTY_MEDIUM = "medium"
DIFFICULTY_HARD   = "hard"
DIFFICULTY_DECREMENT = {
    DIFFICULTY_EASY:   15,
    DIFFICULTY_MEDIUM: 30,
    DIFFICULTY_HARD:   50,
}

# ── Helpers ──────────────────────────────────────────────────────────────────

def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_text_centered(surface, text, font, colour, cx, cy):
    surf = font.render(text, True, colour)
    rect = surf.get_rect(center=(cx, cy))
    surface.blit(surf, rect)
    return rect


def draw_button(surface, font, text, cx, cy, w=220, h=52, hover=False):
    rect = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
    col_a  = BUTTON_A if not hover else lerp_color(BUTTON_A, (180, 150, 255), 0.35)
    col_b  = BUTTON_B if not hover else lerp_color(BUTTON_B, (80, 240, 200),  0.35)
    mid    = (rect.left + rect.right) // 2
    pygame.draw.rect(surface, col_a, rect, border_radius=rect.height // 2)
    half   = pygame.Surface((w // 2, h), pygame.SRCALPHA)
    half.fill((*col_b, 200))
    mask   = pygame.Surface((w // 2, h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w // 2, h),
                     border_top_right_radius=h // 2,
                     border_bottom_right_radius=h // 2)
    half.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(half, (mid, rect.top))
    draw_text_centered(surface, text, font, (255, 255, 255), cx, cy)
    return rect


def random_target_pos(current_pos=None):
    """Return a random (x, y) within the play area, keeping the target fully on screen
    and avoiding the current position (so the target always visibly moves)."""
    pad = TARGET_RADIUS + 10
    min_x, max_x = pad, WIDTH - pad
    min_y, max_y = PLAY_AREA_TOP + pad, HEIGHT - pad

    for _ in range(100):  # try up to 100 times to find a non-overlapping spot
        x = random.randint(min_x, max_x)
        y = random.randint(min_y, max_y)
        if current_pos is None:
            return (x, y)
        dx = x - current_pos[0]
        dy = y - current_pos[1]
        # Ensure new target doesn't spawn on top of the old one
        if math.hypot(dx, dy) > TARGET_RADIUS * 3:
            return (x, y)
    return (x, y)  # fallback


def spawn_pulse_radius(elapsed_ms):
    """Return the draw radius during the one-shot spawn pulse.
    Eases from 0 → TARGET_RADIUS * 1.25 → TARGET_RADIUS over SPAWN_ANIM_MS.
    Uses a simple overshoot curve: sine ease-out with a slight bounce."""
    t = min(elapsed_ms / SPAWN_ANIM_MS, 1.0)          # 0 → 1
    # elastic-like overshoot: ease-out with small overshoot at ~70 %
    if t < 0.7:
        scale = math.sin((t / 0.7) * math.pi / 2) * 1.25   # 0 → 1.25
    else:
        # ease back from 1.25 → 1.0
        sub_t = (t - 0.7) / 0.3                             # 0 → 1
        scale = 1.25 - 0.25 * sub_t                         # 1.25 → 1.0
    return int(TARGET_RADIUS * scale)


def make_explosion(cx, cy, count=10):
    """Create a list of fragment particle dicts centred on (cx, cy)."""
    particles = []
    for i in range(count):
        angle  = (2 * math.pi / count) * i + random.uniform(-0.2, 0.2)
        speed  = random.uniform(90, 190)   # px per second
        radius = random.randint(4, 8)
        particles.append({
            "x":      float(cx),
            "y":      float(cy),
            "vx":     math.cos(angle) * speed,
            "vy":     math.sin(angle) * speed,
            "radius": radius,
            "life":   float(EXPLODE_MS),   # ms remaining
        })
    return particles


def update_explosion(particles, dt):
    """Advance particles and remove dead ones. Returns updated list."""
    alive = []
    for p in particles:
        p["life"] -= dt
        if p["life"] > 0:
            p["x"] += p["vx"] * dt / 1000.0
            p["y"] += p["vy"] * dt / 1000.0
            alive.append(p)
    return alive


def draw_explosion(surface, particles):
    """Draw all live fragment particles with alpha fade."""
    for p in particles:
        alpha = int(255 * (p["life"] / EXPLODE_MS))
        col   = (*TARGET_ACTIVE, alpha)
        r     = max(1, p["radius"])
        # draw onto a small per-particle SRCALPHA surface so alpha works
        size  = r * 2 + 2
        surf  = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(surf, col, (r + 1, r + 1), r)
        surface.blit(surf, (int(p["x"]) - r - 1, int(p["y"]) - r - 1))


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    pygame.init()
    screen  = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("REFLEX")
    clock   = pygame.time.Clock()

    # Fonts
    font_title  = pygame.font.SysFont("Segoe UI", 58, bold=True)
    font_sub    = pygame.font.SysFont("Segoe UI", 22)
    font_score  = pygame.font.SysFont("Segoe UI", 34, bold=True)
    font_big    = pygame.font.SysFont("Segoe UI", 82, bold=True)
    font_btn    = pygame.font.SysFont("Segoe UI", 26, bold=True)
    font_label  = pygame.font.SysFont("Segoe UI", 20)

    # ── Game state ────────────────────────────────────────────────────────────
    state        = STATE_START
    score        = 0
    active_pos   = None   # (x, y) of the current target
    wrong_pos    = None   # (x, y) of the wrongly-clicked target
    wrong_timer  = 0      # ms remaining for the red flash
    WRONG_FLASH  = 500    # ms
    difficulty   = DIFFICULTY_MEDIUM  # current difficulty setting

    # Per-click timer
    click_limit_ms  = TIMER_START_MS
    time_remaining  = TIMER_START_MS

    # Pulse animation
    pulse_t      = 0.0

    # Spawn-in animation
    spawn_elapsed = 0     # ms since current target appeared (for one-shot pulse)

    # Explosion particles  [ {x, y, vx, vy, radius, life} … ]
    explosion_particles = []

    def activate_random():
        nonlocal active_pos, spawn_elapsed
        active_pos    = random_target_pos(active_pos)
        spawn_elapsed = 0   # reset spawn pulse

    def start_game():
        nonlocal state, score, active_pos, wrong_pos, wrong_timer, pulse_t
        nonlocal click_limit_ms, time_remaining, spawn_elapsed, explosion_particles
        state               = STATE_PLAYING
        score               = 0
        active_pos          = None
        wrong_pos           = None
        wrong_timer         = 0
        pulse_t             = 0.0
        click_limit_ms      = TIMER_START_MS
        time_remaining      = TIMER_START_MS
        spawn_elapsed       = 0
        explosion_particles = []
        activate_random()

    def get_time_decrement():
        """Return the TIME_DECREMENT based on current difficulty."""
        return DIFFICULTY_DECREMENT[difficulty]

    # ── Main loop ─────────────────────────────────────────────────────────────
    while True:
        dt = clock.tick(FPS)

        # ── Events ────────────────────────────────────────────────────────────
        mouse_pos   = pygame.mouse.get_pos()
        click_pos   = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                click_pos = event.pos

        # ── Update ────────────────────────────────────────────────────────────
        pulse_t = (pulse_t + dt / 700) % (2 * math.pi)
        pulse   = (math.sin(pulse_t) + 1) / 2

        # Advance spawn-in timer
        if state == STATE_PLAYING:
            spawn_elapsed = min(spawn_elapsed + dt, SPAWN_ANIM_MS)

        # Advance explosion particles
        explosion_particles = update_explosion(explosion_particles, dt)

        if state == STATE_PLAYING:
            if wrong_timer > 0:
                wrong_timer -= dt
                if wrong_timer <= 0:
                    wrong_timer = 0
                    wrong_pos   = None
                    state       = STATE_GAMEOVER

            elif click_pos is not None:
                # Check if the click hit the active target
                hit_active = False
                if active_pos is not None:
                    dx = click_pos[0] - active_pos[0]
                    dy = click_pos[1] - active_pos[1]
                    if math.hypot(dx, dy) <= TARGET_RADIUS:
                        hit_active = True

                if hit_active:
                    # Spawn explosion at the click point before moving the target
                    explosion_particles += make_explosion(click_pos[0], click_pos[1])
                    score += 1
                    click_limit_ms = max(250, click_limit_ms - get_time_decrement())
                    time_remaining = click_limit_ms
                    activate_random()
                else:
                    # Clicked somewhere other than the active target — game over
                    wrong_pos   = click_pos
                    wrong_timer = WRONG_FLASH

        # Button hit detection for start / game-over screens
        btn_cx = WIDTH // 2
        btn_start_cy    = ARENA_CY + 60
        btn_restart_cy  = ARENA_CY + 80
        btn_diff_cy     = ARENA_CY - 80

        if click_pos is not None:
            if state == STATE_START:
                # Check difficulty button
                if abs(click_pos[0] - btn_cx) <= 110 and abs(click_pos[1] - btn_diff_cy) <= 26:
                    if difficulty == DIFFICULTY_EASY:
                        difficulty = DIFFICULTY_MEDIUM
                    elif difficulty == DIFFICULTY_MEDIUM:
                        difficulty = DIFFICULTY_HARD
                    else:
                        difficulty = DIFFICULTY_EASY
                # Check start button
                bx, by = btn_cx, btn_start_cy
                if abs(click_pos[0] - bx) <= 110 and abs(click_pos[1] - by) <= 26:
                    start_game()
            elif state == STATE_GAMEOVER:
                bx, by = btn_cx, btn_restart_cy
                if abs(click_pos[0] - bx) <= 110 and abs(click_pos[1] - by) <= 26:
                    start_game()

        # Timer countdown
        if state == STATE_PLAYING:
            time_remaining -= dt
            if time_remaining <= 0:
                time_remaining = 0
                state = STATE_GAMEOVER

        # ── Draw ──────────────────────────────────────────────────────────────
        screen.fill(BG)

        # Title
        draw_text_centered(screen, "REFLEX", font_title, TEXT_MAIN,
                           WIDTH // 2, 62)
        draw_text_centered(screen, "Click the glowing target — don't miss!",
                           font_sub, TEXT_DIM, WIDTH // 2, 112)

        # Score bar
        if state == STATE_PLAYING:
            draw_text_centered(screen, f"Score: {score}", font_score, TEXT_MAIN,
                               WIDTH // 2, 155)

            secs_left      = time_remaining / 1000.0
            limit_secs     = click_limit_ms / 1000.0
            timer_fraction = max(0.0, time_remaining / click_limit_ms) if click_limit_ms > 0 else 0.0
            if timer_fraction > 0.5:
                bar_colour = lerp_color(TEXT_SCORE, (255, 180, 0), (1.0 - timer_fraction) * 2)
            else:
                bar_colour = lerp_color((255, 180, 0), TARGET_WRONG, (0.5 - timer_fraction) * 2)

            timer_bar_width = 300
            timer_bar_x = (WIDTH - timer_bar_width) // 2
            timer_bar_y = 192
            pygame.draw.rect(screen, (60, 60, 90),
                             (timer_bar_x, timer_bar_y, timer_bar_width, 14), border_radius=7)
            filled_w = int(timer_bar_width * timer_fraction)
            if filled_w > 0:
                pygame.draw.rect(screen, bar_colour,
                                 (timer_bar_x, timer_bar_y, filled_w, 14), border_radius=7)
            timer_text = f"Time to click: {secs_left:.2f}s  (limit {limit_secs:.2f}s)"
            draw_text_centered(screen, timer_text, font_label, bar_colour,
                               WIDTH // 2, timer_bar_y - 16)

        # ── Draw active target ────────────────────────────────────────────────
        if state == STATE_PLAYING and active_pos is not None:
            pos = active_pos

            # One-shot spawn pulse overrides idle pulse while animation is running
            if spawn_elapsed < SPAWN_ANIM_MS:
                r = spawn_pulse_radius(spawn_elapsed)
            else:
                r = TARGET_RADIUS

            colour = lerp_color(TARGET_ACTIVE, (160, 255, 235), 0.25 * pulse)
            pygame.draw.circle(screen, colour, pos, r)
            pygame.draw.circle(screen, TARGET_ACTIVE, pos, r, 3)

        # Explosion fragments (drawn above everything in the play area)
        if explosion_particles:
            draw_explosion(screen, explosion_particles)

        # Wrong-click flash
        if wrong_pos is not None:
            pygame.draw.circle(screen, TARGET_WRONG, wrong_pos, TARGET_RADIUS)
            pygame.draw.circle(screen, (255, 120, 140), wrong_pos, TARGET_RADIUS, 3)

        # ── Start overlay ─────────────────────────────────────────────────────
        if state == STATE_START:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((13, 13, 26, 180))
            screen.blit(overlay, (0, 0))

            draw_text_centered(screen, "Ready?", font_score, TEXT_MAIN,
                               ARENA_CX, ARENA_CY - 30)

            # Difficulty button
            diff_text = f"Difficulty: {difficulty.upper()}"
            hover_diff = (abs(mouse_pos[0] - btn_cx) <= 110 and
                          abs(mouse_pos[1] - btn_diff_cy) <= 26)
            draw_button(screen, font_btn, diff_text,
                        btn_cx, btn_diff_cy, hover=hover_diff)

            hover = (abs(mouse_pos[0] - btn_cx) <= 110 and
                     abs(mouse_pos[1] - btn_start_cy) <= 26)
            draw_button(screen, font_btn, "START GAME",
                        btn_cx, btn_start_cy, hover=hover)

        # ── Game-over overlay ─────────────────────────────────────────────────
        if state == STATE_GAMEOVER:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((13, 13, 26, 200))
            screen.blit(overlay, (0, 0))

            draw_text_centered(screen, "Game Over", font_score, TEXT_MAIN,
                               ARENA_CX, ARENA_CY - 80)
            draw_text_centered(screen, str(score), font_big, TEXT_SCORE,
                               ARENA_CX, ARENA_CY - 10)
            draw_text_centered(screen, "points", font_label, TEXT_DIM,
                               ARENA_CX, ARENA_CY + 52)

            hover = (abs(mouse_pos[0] - btn_cx) <= 110 and
                     abs(mouse_pos[1] - btn_restart_cy) <= 26)
            draw_button(screen, font_btn, "PLAY AGAIN",
                        btn_cx, btn_restart_cy, hover=hover)

        pygame.display.flip()


if __name__ == "__main__":
    main()

