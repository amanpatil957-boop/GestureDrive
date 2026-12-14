
import pygame
import sys

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 800
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GestureDrive AI - Racing Game")

clock = pygame.time.Clock()

# Colors
BLACK = (15, 15, 20)
DARK_GRAY = (45, 45, 50)
WHITE = (255, 255, 255)
GREEN = (0, 220, 100)
RED = (230, 40, 50)
BLUE = (40, 140, 255)
YELLOW = (255, 220, 50)

# Fonts
font = pygame.font.Font(None, 36)
large_font = pygame.font.Font(None, 60)

# Road settings
ROAD_LEFT = 180
ROAD_WIDTH = 440
LANE_WIDTH = ROAD_WIDTH // 3

# Player car settings
car_width = 55
car_height = 95

car_x = WIDTH // 2 - car_width // 2
car_y = HEIGHT - 140

car_speed = 5
score = 0

# Road marking animation
line_y = 0

running = True

while running:

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    # Keyboard controls for initial testing
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        car_x -= car_speed

    if keys[pygame.K_RIGHT]:
        car_x += car_speed

    # Keep car inside the road
    car_x = max(
        ROAD_LEFT + 10,
        min(car_x, ROAD_LEFT + ROAD_WIDTH - car_width - 10)
    )

    # Background
    screen.fill(BLACK)

    # Draw road
    pygame.draw.rect(
        screen,
        DARK_GRAY,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    # Road borders
    pygame.draw.line(
        screen,
        WHITE,
        (ROAD_LEFT, 0),
        (ROAD_LEFT, HEIGHT),
        5
    )

    pygame.draw.line(
        screen,
        WHITE,
        (ROAD_LEFT + ROAD_WIDTH, 0),
        (ROAD_LEFT + ROAD_WIDTH, HEIGHT),
        5
    )

    # Draw moving lane markings
    line_y += 8

    if line_y >= 80:
        line_y = 0
        score += 1

    for lane in range(1, 3):

        lane_x = ROAD_LEFT + lane * LANE_WIDTH

        for y in range(-80, HEIGHT, 80):

            pygame.draw.rect(
                screen,
                YELLOW,
                (lane_x - 3, y + line_y, 6, 40)
            )

    # Draw player car
    car_rect = pygame.Rect(
        car_x,
        car_y,
        car_width,
        car_height
    )

    pygame.draw.rect(
        screen,
        BLUE,
        car_rect,
        border_radius=12
    )

    # Car windshield
    pygame.draw.rect(
        screen,
        (160, 220, 255),
        (car_x + 8, car_y + 15, car_width - 16, 25),
        border_radius=5
    )

    # Car front lights
    pygame.draw.rect(
        screen,
        WHITE,
        (car_x + 5, car_y + 3, 12, 6)
    )

    pygame.draw.rect(
        screen,
        WHITE,
        (car_x + car_width - 17, car_y + 3, 12, 6)
    )

    # Display score
    score_text = font.render(
        f"Distance: {score} m",
        True,
        WHITE
    )

    screen.blit(score_text, (20, 20))

    # Display speed
    speed_text = font.render(
        "Speed: 100 km/h",
        True,
        GREEN
    )

    screen.blit(speed_text, (20, 60))

    # Game title
    title = font.render(
        "GESTUREDRIVE AI",
        True,
        WHITE
    )

    screen.blit(title, (WIDTH - 270, 20))

    pygame.display.update()

    clock.tick(60)

# Exit
pygame.quit()
sys.exit()
