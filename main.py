
import pygame
import random
import sys
import os

# Game constants
WIDTH, HEIGHT = 600, 800
FPS = 60

PLAYER_WIDTH, PLAYER_HEIGHT = 50, 30
ASTEROID_SIZE = 40
STAR_COUNT = 80

ASTEROID_EVENT = pygame.USEREVENT + 1
ASTEROID_SPAWN_MS = 600

pygame.init()
pygame.display.set_caption("Galaxy Dodger")
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
GREY = (150, 150, 150)
YELLOW = (255, 230, 150)
RED = (255, 80, 80)
BLUE = (80, 160, 255)
BLACK = (10, 10, 25)

font_big = pygame.font.SysFont("consolas", 50)
font_medium = pygame.font.SysFont("consolas", 30)
font_small = pygame.font.SysFont("consolas", 20)

def draw_text(text, font, color, surface, x, y, center=True):
    render = font.render(text, True, color)
    rect = render.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(render, rect)

class Star:
    def __init__(self):
        self.x = random.randrange(0, WIDTH)
        self.y = random.randrange(0, HEIGHT)
        self.speed = random.randint(1, 4)
        self.size = random.randint(1, 3)

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = 0
            self.x = random.randrange(0, WIDTH)

    def draw(self, surface):
        pygame.draw.circle(surface, (200, 200, 255), (self.x, self.y), self.size)

class Player:
    def __init__(self):
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.reset()

    def reset(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 80
        self.speed = 7
        self.lives = 3

    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                           self.width, self.height)

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed

        self.x = max(self.width // 2, min(WIDTH - self.width // 2, self.x))

    def draw(self, surface):
        # Simple spaceship triangle
        points = [
            (self.x, self.y - self.height // 2),
            (self.x - self.width // 2, self.y + self.height // 2),
            (self.x + self.width // 2, self.y + self.height // 2),
        ]
        pygame.draw.polygon(surface, BLUE, points)
        pygame.draw.polygon(surface, WHITE, points, 2)

class Asteroid:
    def __init__(self):
        self.size = ASTEROID_SIZE + random.randint(-10, 15)
        self.x = random.randint(self.size, WIDTH - self.size)
        self.y = -self.size
        self.speed = random.randint(4, 9)
        self.angle = random.random() * 360
        self.rotation_speed = random.choice([-3, -2, -1, 1, 2, 3])

    def update(self):
        self.y += self.speed
        self.angle = (self.angle + self.rotation_speed) % 360

    def off_screen(self):
        return self.y - self.size > HEIGHT + 50

    def get_rect(self):
        return pygame.Rect(self.x - self.size // 2, self.y - self.size // 2,
                           self.size, self.size)

    def draw(self, surface):
        rect = self.get_rect()
        pygame.draw.circle(surface, GREY, rect.center, self.size // 2)
        pygame.draw.circle(surface, (100, 100, 100), rect.center, self.size // 2, 3)
        # small craters
        pygame.draw.circle(surface, (80, 80, 80),
                           (rect.centerx - self.size // 4, rect.centery - self.size // 4),
                           self.size // 6)
        pygame.draw.circle(surface, (80, 80, 80),
                           (rect.centerx + self.size // 5, rect.centery),
                           self.size // 7)

def game_loop():
    running = True
    playing = False

    player = Player()
    asteroids = []
    stars = [Star() for _ in range(STAR_COUNT)]

    score = 0
    best_score = 0
    pygame.time.set_timer(ASTEROID_EVENT, ASTEROID_SPAWN_MS)

    while running:
        dt = clock.tick(FPS)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                    break
                if event.key == pygame.K_SPACE and not playing:
                    # start or restart
                    playing = True
                    player.reset()
                    asteroids.clear()
                    score = 0
                    pygame.time.set_timer(ASTEROID_EVENT, ASTEROID_SPAWN_MS)

            if event.type == ASTEROID_EVENT and playing:
                asteroids.append(Asteroid())

        if not running:
            break

        # UPDATE
        for s in stars:
            s.update()

        if playing:
            player.update(keys)
            for a in asteroids:
                a.update()

            # remove off-screen
            asteroids = [a for a in asteroids if not a.off_screen()]

            # collisions
            player_rect = player.get_rect()
            for a in asteroids:
                if player_rect.colliderect(a.get_rect()):
                    asteroids.remove(a)
                    player.lives -= 1
                    if player.lives <= 0:
                        playing = False
                        best_score = max(best_score, score)
                        pygame.time.set_timer(ASTEROID_EVENT, 0)
                    break

            # increase score
            score += 1

        # DRAW
        screen.fill(BLACK)

        for s in stars:
            s.draw(screen)

        # HUD
        draw_text(f"Score: {score}", font_small, YELLOW, screen, 10, 10, center=False)
        draw_text(f"Best: {best_score}", font_small, YELLOW, screen, WIDTH - 10, 10, center=False)
        draw_text(f"Lives: {player.lives}", font_small, YELLOW, screen, 10, 30, center=False)

        if playing:
            player.draw(screen)
            for a in asteroids:
                a.draw(screen)
        else:
            # title / game over screen
            draw_text("GALAXY DODGER", font_big, WHITE, screen, WIDTH // 2, HEIGHT // 2 - 80)
            if score == 0:
                draw_text("Move: A / D or Arrow Keys", font_medium, WHITE, screen,
                          WIDTH // 2, HEIGHT // 2)
                draw_text("Press SPACE to start", font_medium, YELLOW, screen,
                          WIDTH // 2, HEIGHT // 2 + 60)
            else:
                draw_text(f"Final Score: {score}", font_medium, WHITE, screen,
                          WIDTH // 2, HEIGHT // 2)
                draw_text("Press SPACE to play again", font_medium, YELLOW, screen,
                          WIDTH // 2, HEIGHT // 2 + 60)
                draw_text("ESC to quit", font_small, WHITE, screen,
                          WIDTH // 2, HEIGHT // 2 + 110)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    game_loop()
