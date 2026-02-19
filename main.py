import pygame
import random
import sys
import os

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
LIGHT_BLUE = (173, 216, 230)
DARK_GREEN = (0, 100, 0)
GRAY = (128, 128, 128)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

PLAYER_SIZE = 40
PLAYER_SPEED = 40
PLAYER_START_X = SCREEN_WIDTH // 2
PLAYER_START_Y = SCREEN_HEIGHT - 100

CAR_SPEED_MIN = 3
CAR_SPEED_MAX = 8
CAR_SIZE = (60, 40)
LOG_SPEED = 2
LOG_SIZE = (100, 40)

LEVEL_COUNT = 5
LEVEL_WIDTH = 2000


class Frog:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = PLAYER_SIZE
        self.height = PLAYER_SIZE
        self.speed = PLAYER_SPEED
        self.start_x = x
        self.start_y = y
        self.on_log = False
        self.log_speed = 0
        self.alive = True
        self.animation_frame = 0
        self.color = GREEN

    def update(self):
        if self.on_log:
            self.x += self.log_speed

        self.animation_frame += 1
        if self.animation_frame > 10:
            self.animation_frame = 0
            if self.color == GREEN:
                self.color = DARK_GREEN
            else:
                self.color = GREEN

    def move(self, dx, dy):
        if not self.alive:
            return False

        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed

        if 0 <= new_x <= SCREEN_WIDTH - self.width:
            self.x = new_x
        if 0 <= new_y <= SCREEN_HEIGHT - self.height:
            self.y = new_y
            return True
        return False

    def reset(self):
        self.x = self.start_x
        self.y = self.start_y
        self.on_log = False
        self.log_speed = 0
        self.alive = True

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        eye_size = 5
        pygame.draw.circle(screen, WHITE, (self.x + 10, self.y + 10), eye_size)
        pygame.draw.circle(screen, WHITE, (self.x + 30, self.y + 10), eye_size)
        pygame.draw.circle(screen, BLACK, (self.x + 12, self.y + 10), 2)
        pygame.draw.circle(screen, BLACK, (self.x + 32, self.y + 10), 2)


class Car:
    def __init__(self, x, y, direction):
        self.x = x
        self.y = y
        self.width = CAR_SIZE[0]
        self.height = CAR_SIZE[1]
        self.direction = direction
        self.speed = random.randint(CAR_SPEED_MIN, CAR_SPEED_MAX) * direction
        colors = [RED, BLUE, YELLOW, ORANGE, PURPLE]
        self.color = random.choice(colors)

    def update(self):
        self.x += self.speed

        if self.direction > 0 and self.x > LEVEL_WIDTH:
            self.x = -self.width
        elif self.direction < 0 and self.x < -self.width:
            self.x = LEVEL_WIDTH

    def draw(self, screen, camera_x):
        pygame.draw.rect(screen, self.color,
                         (self.x - camera_x, self.y, self.width, self.height))
        wheel_color = BLACK
        pygame.draw.rect(screen, wheel_color,
                         (self.x - camera_x + 5, self.y - 5, 10, 5))
        pygame.draw.rect(screen, wheel_color,
                         (self.x - camera_x + self.width - 15, self.y - 5, 10, 5))
        pygame.draw.rect(screen, wheel_color,
                         (self.x - camera_x + 5, self.y + self.height, 10, 5))
        pygame.draw.rect(screen, wheel_color,
                         (self.x - camera_x + self.width - 15, self.y + self.height, 10, 5))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Log:
    def __init__(self, x, y, speed):
        self.x = x
        self.y = y
        self.width = LOG_SIZE[0]
        self.height = LOG_SIZE[1]
        self.speed = speed
        self.color = BROWN

    def update(self):
        self.x += self.speed

        if self.speed > 0 and self.x > LEVEL_WIDTH:
            self.x = -self.width
        elif self.speed < 0 and self.x < -self.width:
            self.x = LEVEL_WIDTH

    def draw(self, screen, camera_x):
        pygame.draw.rect(screen, self.color,
                         (self.x - camera_x, self.y, self.width, self.height))
        for i in range(3):
            x_pos = self.x - camera_x + 20 + i * 30
            pygame.draw.line(screen, BLACK, (x_pos, self.y),
                             (x_pos, self.y + self.height), 2)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Level:
    def __init__(self, level_num):
        self.level_num = level_num
        self.cars = []
        self.logs = []
        self.road_y_positions = []
        self.water_y_positions = []
        self.safe_zones = []

        self.generate_level()

    def generate_level(self):
        difficulty = self.level_num

        for i in range(4 + difficulty):
            y = 150 + i * 60
            self.road_y_positions.append(y)

            direction = 1 if i % 2 == 0 else -1
            for j in range(3 + difficulty):
                x = random.randint(0, LEVEL_WIDTH)
                car = Car(x, y, direction)
                self.cars.append(car)

        for i in range(3 + difficulty // 2):
            y = 400 + i * 60
            self.water_y_positions.append(y)

            speed = LOG_SPEED * (1 if i % 2 == 0 else -1)
            for j in range(2 + difficulty):
                x = random.randint(0, LEVEL_WIDTH)
                log = Log(x, y, speed)
                self.logs.append(log)

        self.safe_zones.append(pygame.Rect(0, SCREEN_HEIGHT - 100, LEVEL_WIDTH, 60))
        for i in range(3):
            self.safe_zones.append(pygame.Rect(i * 250 + 100, 50, 150, 60))

    def update(self):
        for car in self.cars:
            car.update()
        for log in self.logs:
            log.update()

    def draw(self, screen, camera_x):
        for y in self.road_y_positions:
            pygame.draw.rect(screen, GRAY, (0, y, LEVEL_WIDTH, 50))
            for x in range(0, LEVEL_WIDTH, 50):
                pygame.draw.rect(screen, WHITE, (x, y + 20, 30, 5))

        for y in self.water_y_positions:
            pygame.draw.rect(screen, BLUE, (0, y, LEVEL_WIDTH, 50))

        for car in self.cars:
            car.draw(screen, camera_x)

        for log in self.logs:
            log.draw(screen, camera_x)

        for zone in self.safe_zones[1:]:
            pygame.draw.rect(screen, DARK_GREEN,
                             (zone.x - camera_x, zone.y, zone.width, zone.height), 3)
            font = pygame.font.Font(None, 36)
            text = font.render("F", True, DARK_GREEN)
            screen.blit(text, (zone.x - camera_x + 60, zone.y + 15))


class Camera:
    def __init__(self, width, height):
        self.x = 0
        self.width = width
        self.height = height

    def update(self, target_x):
        target_camera_x = -target_x + SCREEN_WIDTH // 2
        self.x = min(0, target_camera_x)
        self.x = max(-(self.width - SCREEN_WIDTH), self.x)


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-5, -1)
        self.color = color
        self.size = random.randint(2, 5)
        self.lifetime = 30

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2
        self.lifetime -= 1

    def draw(self, screen, camera_x):
        if self.lifetime > 0:
            alpha = self.lifetime / 30
            size = int(self.size * alpha)
            if size > 0:
                pygame.draw.circle(screen, self.color,
                                   (int(self.x - camera_x), int(self.y)), size)


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, color):
        for _ in range(20):
            self.particles.append(Particle(x, y, color))

    def update(self):
        self.particles = [p for p in self.particles if p.lifetime > 0]
        for particle in self.particles:
            particle.update()

    def draw(self, screen, camera_x):
        for particle in self.particles:
            particle.draw(screen, camera_x)


class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.font = pygame.font.Font(None, 36)

    def draw(self, screen):
        pygame.draw.rect(screen, self.current_color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)
        text_surface = self.font.render(self.text, True, BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            if self.rect.collidepoint(event.pos):
                self.current_color = self.hover_color
            else:
                self.current_color = self.color

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False


class GameUI:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        self.score = 0
        self.lives = 3
        self.level = 1
        self.highscore = 0

        button_width = 200
        button_height = 50
        center_x = SCREEN_WIDTH // 2 - button_width // 2

        self.start_button = Button(center_x, 300, button_width, button_height,
                                   "Старт", GREEN, DARK_GREEN)
        self.quit_button = Button(center_x, 370, button_width, button_height,
                                  "Выход", RED, (200, 0, 0))

    def update_score(self, points):
        self.score += points

    def draw_game(self):
        score_text = self.font.render(f"Счет: {self.score}", True, BLACK)
        self.screen.blit(score_text, (10, 10))

        lives_text = self.font.render(f"Жизни: {self.lives}", True, BLACK)
        self.screen.blit(lives_text, (10, 50))

        level_text = self.font.render(f"Уровень: {self.level}", True, BLACK)
        self.screen.blit(level_text, (10, 90))

        highscore_text = self.font.render(f"Рекорд: {self.highscore}", True, BLACK)
        self.screen.blit(highscore_text, (SCREEN_WIDTH - 150, 10))

    def draw_start_screen(self):
        self.screen.fill(LIGHT_BLUE)

        title = self.big_font.render("FROG ADVENTURE", True, DARK_GREEN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)

        subtitle = self.font.render("Помоги лягушке перебраться через дорогу!", True, BLACK)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle, subtitle_rect)

        controls = [
            "Управление: СТРЕЛКИ",
            "ESC - пауза",
            "Цель: Добраться до зеленых зон"
        ]
        y = 450
        for control in controls:
            text = self.font.render(control, True, BLACK)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(text, text_rect)
            y += 30

        self.start_button.draw(self.screen)
        self.quit_button.draw(self.screen)

    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        text = self.big_font.render("GAME OVER", True, RED)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text, text_rect)

        score_text = self.font.render(f"Счет: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(score_text, score_rect)

    def draw_level_complete(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(GREEN)
        self.screen.blit(overlay, (0, 0))

        text = self.big_font.render(f"Уровень {self.level} пройден!", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text, text_rect)

    def draw_pause(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        text = self.big_font.render("ПАУЗА", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text, text_rect)

        tip = self.font.render("Нажмите ESC для продолжения", True, WHITE)
        tip_rect = tip.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(tip, tip_rect)


class SoundManager:
    def __init__(self):
        self.sounds_enabled = True

    def play_jump(self):
        if self.sounds_enabled:
            print("*прыжок*")

    def play_splash(self):
        if self.sounds_enabled:
            print("*бульк*")

    def play_crash(self):
        if self.sounds_enabled:
            print("*бип*")

    def play_level_complete(self):
        if self.sounds_enabled:
            print("*уровень пройден*")


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Frog Adventure")
        self.clock = pygame.time.Clock()

        self.ui = GameUI(self.screen)
        self.sounds = SoundManager()
        self.particles = ParticleSystem()

        self.frog = None
        self.level = None
        self.camera = None

        self.running = True
        self.game_active = False
        self.paused = False
        self.game_over = False
        self.level_complete = False
        self.level_complete_timer = 0

        self.load_highscore()

    def load_highscore(self):
        try:
            if os.path.exists("highscore.txt"):
                with open("highscore.txt", "r") as f:
                    self.ui.highscore = int(f.read())
        except:
            self.ui.highscore = 0

    def save_highscore(self):
        try:
            with open("highscore.txt", "w") as f:
                f.write(str(max(self.ui.highscore, self.ui.score)))
        except:
            pass

    def new_game(self):
        self.frog = Frog(PLAYER_START_X, PLAYER_START_Y)
        self.level = Level(1)
        self.camera = Camera(LEVEL_WIDTH, SCREEN_HEIGHT)
        self.game_active = True
        self.paused = False
        self.game_over = False
        self.level_complete = False
        self.ui.score = 0
        self.ui.lives = 3
        self.ui.level = 1

    def next_level(self):
        if self.ui.level < LEVEL_COUNT:
            self.ui.level += 1
            self.level = Level(self.ui.level)
            self.frog.reset()
            self.level_complete = False
            self.sounds.play_level_complete()
        else:
            self.game_active = False
            self.save_highscore()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if not self.game_active:
                if self.ui.start_button.handle_event(event):
                    self.new_game()
                if self.ui.quit_button.handle_event(event):
                    self.running = False
            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        if self.frog.move(0, -1):
                            self.sounds.play_jump()
                    elif event.key == pygame.K_DOWN:
                        if self.frog.move(0, 1):
                            self.sounds.play_jump()
                    elif event.key == pygame.K_LEFT:
                        if self.frog.move(-1, 0):
                            self.sounds.play_jump()
                    elif event.key == pygame.K_RIGHT:
                        if self.frog.move(1, 0):
                            self.sounds.play_jump()
                    elif event.key == pygame.K_ESCAPE:
                        self.paused = not self.paused

    def check_collisions(self):
        if not self.frog.alive or self.paused or self.level_complete:
            return

        frog_rect = pygame.Rect(self.frog.x, self.frog.y,
                                self.frog.width, self.frog.height)

        for car in self.level.cars:
            if frog_rect.colliderect(car.get_rect()):
                self.frog.alive = False
                self.particles.emit(self.frog.x + self.frog.width // 2,
                                    self.frog.y + self.frog.height // 2, RED)
                self.sounds.play_crash()
                self.ui.lives -= 1
                break

        self.frog.on_log = False
        for log in self.level.logs:
            if frog_rect.colliderect(log.get_rect()):
                self.frog.on_log = True
                self.frog.log_speed = log.speed
                break

        frog_center_y = self.frog.y + self.frog.height // 2
        for water_y in self.level.water_y_positions:
            if abs(frog_center_y - (water_y + 25)) < 30:
                if not self.frog.on_log:
                    self.frog.alive = False
                    self.particles.emit(self.frog.x + self.frog.width // 2,
                                        self.frog.y + self.frog.height // 2, BLUE)
                    self.sounds.play_splash()
                    self.ui.lives -= 1
                break

        for zone in self.level.safe_zones:
            if zone.colliderect(frog_rect) and self.frog.y < 150:
                self.ui.update_score(100 * self.ui.level)
                self.level_complete = True
                self.level_complete_timer = 60
                break

    def update(self):
        if not self.game_active or self.paused:
            return

        if self.game_over:
            return

        if self.level_complete:
            self.level_complete_timer -= 1
            if self.level_complete_timer <= 0:
                self.next_level()
            return

        self.frog.update()
        self.level.update()
        self.camera.update(self.frog.x)
        self.particles.update()

        self.check_collisions()

        if self.ui.lives <= 0:
            self.game_over = True
            self.save_highscore()

        if self.ui.score > self.ui.highscore:
            self.ui.highscore = self.ui.score

    def draw(self):
        if not self.game_active:
            self.ui.draw_start_screen()
        else:
            self.screen.fill(LIGHT_BLUE)
            self.level.draw(self.screen, self.camera.x)

            frog_screen_x = self.frog.x - self.camera.x
            frog_screen_y = self.frog.y
            old_x = self.frog.x
            self.frog.x = frog_screen_x
            self.frog.draw(self.screen)
            self.frog.x = old_x

            self.particles.draw(self.screen, self.camera.x)
            self.ui.draw_game()

            if self.game_over:
                self.ui.draw_game_over()
            elif self.paused:
                self.ui.draw_pause()
            elif self.level_complete:
                self.ui.draw_level_complete()

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()