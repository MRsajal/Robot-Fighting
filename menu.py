import pygame
import sys
from main import run_game

pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 500
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Robot Fighting Game - Menu")
font = pygame.font.Font(None, 60)
small_font = pygame.font.Font(None, 40)

def draw_text(text, font, color, surface, x, y):
    txt=font.render(text, True, color)
    rect=txt.get_rect(center=(x, y))
    surface.blit(txt, rect)

def start_menu():
    while True:
        screen.fill((20, 20, 20))
        draw_text("Robot Fighting Game", font, (255, 255, 255), screen, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4)
        draw_text("Press ENTER to Start", small_font, (255, 255, 255), screen, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        draw_text("Press ESC to Quit", small_font, (255, 255, 255), screen, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    run_game()
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        pygame.display.flip()

if __name__ == "__main__":
    start_menu()