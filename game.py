import pygame
import sys
from games import GAME_REGISTRY

WIDTH, HEIGHT = 700, 820
FPS = 60

BG = (13, 13, 26)
TEXT_MAIN = (200, 184, 255)
TEXT_DIM = (120, 120, 170)
CARD_BG = (30, 30, 50)
CARD_HOVER = (40, 40, 65)
BUTTON_A = (124, 92, 252)
BUTTON_B = (0, 212, 170)


def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_text_centered(surface, text, font, colour, cx, cy):
    surf = font.render(text, True, colour)
    rect = surf.get_rect(center=(cx, cy))
    surface.blit(surf, rect)
    return rect


def draw_button(surface, font, text, cx, cy, w=220, h=52, hover=False):
    rect = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
    col_a = BUTTON_A if not hover else lerp_color(BUTTON_A, (180, 150, 255), 0.35)
    col_b = BUTTON_B if not hover else lerp_color(BUTTON_B, (80, 240, 200), 0.35)
    mid = (rect.left + rect.right) // 2
    pygame.draw.rect(surface, col_a, rect, border_radius=rect.height // 2)
    half = pygame.Surface((w // 2, h), pygame.SRCALPHA)
    half.fill((*col_b, 200))
    mask = pygame.Surface((w // 2, h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w // 2, h),
                     border_top_right_radius=h // 2,
                     border_bottom_right_radius=h // 2)
    half.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(half, (mid, rect.top))
    draw_text_centered(surface, text, font, (255, 255, 255), cx, cy)
    return rect


def draw_game_card(surface, game_id, game_info, x, y, w, h, is_hovered, fnt_btn, fnt_lbl):
    rect = pygame.Rect(x, y, w, h)
    bg_color = CARD_HOVER if is_hovered else CARD_BG
    pygame.draw.rect(surface, bg_color, rect, border_radius=12)
    pygame.draw.rect(surface, (60, 60, 90), rect, 2, border_radius=12)

    thumb_x = x + 20
    if game_info.thumbnail:
        thumb_rect = game_info.thumbnail.get_rect(midleft=(thumb_x, y + h // 2))
        surface.blit(game_info.thumbnail, thumb_rect)

    text_x = thumb_x + 140
    draw_text_centered(surface, game_info.name, fnt_btn, TEXT_MAIN,
                       text_x, y + h // 2 - 14)
    desc_surf = fnt_lbl.render(game_info.description, True, TEXT_DIM)
    desc_rect = desc_surf.get_rect(midleft=(text_x, y + h // 2 + 16))
    surface.blit(desc_surf, desc_rect)


class GameCard:
    def __init__(self, game_id, game_info, x, y, w, h):
        self.game_id = game_id
        self.game_info = game_info
        self.rect = pygame.Rect(x, y, w, h)

    def collide_point(self, px, py):
        return self.rect.collidepoint(px, py)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Game Center")
    clock = pygame.time.Clock()

    font_title = pygame.font.SysFont("Segoe UI", 48, bold=True)
    font_sub = pygame.font.SysFont("Segoe UI", 22)
    font_btn = pygame.font.SysFont("Segoe UI", 24, bold=True)
    font_label = pygame.font.SysFont("Segoe UI", 16)

    card_width = 520
    card_height = 90
    card_spacing = 20
    total_cards_height = len(GAME_REGISTRY) * card_height + (len(GAME_REGISTRY) - 1) * card_spacing
    start_y = (HEIGHT - total_cards_height) // 2 + 40

    game_cards = []
    for i, (game_id, game_info) in enumerate(GAME_REGISTRY.items()):
        y = start_y + i * (card_height + card_spacing)
        card = GameCard(game_id, game_info, WIDTH // 2 - card_width // 2, y, card_width, card_height)
        game_cards.append(card)

    hovered_card = None

    while True:
        dt = clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()
        click_pos = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                click_pos = event.pos

        hovered_card = None
        for card in game_cards:
            if card.collide_point(*mouse_pos):
                hovered_card = card
                break

        if click_pos:
            for card in game_cards:
                if card.collide_point(*click_pos):
                    game_info = card.game_info
                    result = game_info.run(screen, clock, (
                        pygame.font.SysFont("Segoe UI", 58, bold=True),
                        pygame.font.SysFont("Segoe UI", 22),
                        pygame.font.SysFont("Segoe UI", 34, bold=True),
                        pygame.font.SysFont("Segoe UI", 82, bold=True),
                        pygame.font.SysFont("Segoe UI", 26, bold=True),
                        pygame.font.SysFont("Segoe UI", 20),
                    ))
                    if result is None:
                        pygame.quit()
                        sys.exit()
                    break

        screen.fill(BG)

        draw_text_centered(screen, "GAME CENTER", font_title, TEXT_MAIN,
                           WIDTH // 2, 80)
        draw_text_centered(screen, "Select a game to play", font_sub, TEXT_DIM,
                           WIDTH // 2, 130)

        for card in game_cards:
            is_hovered = card == hovered_card
            draw_game_card(screen, card.game_id, card.game_info,
                           card.rect.x, card.rect.y, card.rect.width, card.rect.height,
                           is_hovered, font_btn, font_label)

        pygame.display.flip()


if __name__ == "__main__":
    main()
