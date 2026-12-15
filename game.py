
import pygame
import sys
import random
import cv2
import mediapipe as mp
import math

pygame.init()

# ==========================================
# 1. GAME CONFIGURATION
# ==========================================

WIDTH = 1000
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GestureDrive AI - Driving Simulator")

clock = pygame.time.Clock()

# ==========================================
# WEBCAM AND MEDIAPIPE INITIALIZATION
# ==========================================

camera = cv2.VideoCapture(0)
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6
)

camera_available = camera.isOpened()

# Colors
SKY = (105, 185, 235)
GRASS = (45, 135, 55)
ROAD = (65, 65, 70)
WHITE = (245, 245, 245)
YELLOW = (255, 210, 40)
DARK = (25, 25, 30)
BLUE = (25, 105, 225)
GREEN = (80, 255, 120)
RED = (230, 40, 40)

font = pygame.font.Font(None, 34)
large_font = pygame.font.Font(None, 65)
small_font = pygame.font.Font(None, 22)

# ==========================================
# 2. PLAYER SETTINGS
# ==========================================

car_x = WIDTH // 2
car_y = 525
car_speed = 6

# Gesture steering settings
steering_enabled = True
steering_sensitivity = 500
steering_smoothing = 0.15
steering_dead_zone = 0.08

# ==========================================
# 3. GAME SETTINGS
# ==========================================

road_position = 0
distance = 0
game_speed = 7
score = 0
game_over = False

# ==========================================
# 4. TRAFFIC SETTINGS
# ==========================================

traffic_cars = []

traffic_colors = [
    (220, 40, 40),
    (240, 190, 30),
    (30, 180, 100),
    (230, 230, 230),
    (140, 70, 200)
]

# ==========================================
# 5. SCENERY SETTINGS
# ==========================================

scenery_objects = []


# ==========================================
# 6. TEXT FUNCTION
# ==========================================

def draw_text(text, x, y, color=WHITE):
    image = font.render(text, True, color)
    screen.blit(image, (x, y))


# ==========================================
# WEBCAM HAND DETECTION
# ==========================================

def point_distance(point1, point2):
    return math.sqrt(
        (point1.x - point2.x) ** 2 +
        (point1.y - point2.y) ** 2
    )


def recognize_gesture(hand):
    landmarks = hand.landmark

    # Check whether the four fingers are extended.
    fingers = [(8, 6), (12, 10), (16, 14), (20, 18)]
    extended = []

    for tip, pip in fingers:
        extended.append(landmarks[tip].y < landmarks[pip].y)

    index, middle, ring, little = extended

    thumb_extended = (
        point_distance(landmarks[4], landmarks[2]) >
        point_distance(landmarks[3], landmarks[2]) * 1.2
    )

    if thumb_extended and not any(extended):
        return "THUMBS UP"

    if all(extended) and thumb_extended:
        return "OPEN PALM"

    if not any(extended) and not thumb_extended:
        return "FIST"

    if index and middle and not ring and not little:
        return "PEACE"

    return "UNKNOWN"


def read_webcam():
    """Capture webcam frame, detect gesture and track palm position."""

    if not camera_available:
        return None, "CAMERA OFF", None

    success, frame = camera.read()

    if not success:
        return None, "CAMERA ERROR", None

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    gesture_label = "NO HAND"
    palm_x = None

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            gesture_label = recognize_gesture(hand_landmarks)
            palm_x = hand_landmarks.landmark[9].x

    rgb_display = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    frame_surface = pygame.image.fromstring(
        rgb_display.tobytes(),
        (rgb_display.shape[1], rgb_display.shape[0]),
        "RGB"
    )

    return frame_surface, gesture_label, palm_x

def draw_camera_panel(camera_surface, gesture_label):
    """Show the live webcam preview inside the driving game window."""

    panel_x = WIDTH - 175
    panel_y = 88
    panel_width = 160
    panel_height = 120

    pygame.draw.rect(
        screen,
        (15, 20, 28),
        (panel_x - 4, panel_y - 4, panel_width + 8, panel_height + 8),
        border_radius=6
    )

    if camera_surface is not None:
        preview = pygame.transform.smoothscale(
            camera_surface,
            (panel_width, panel_height)
        )
        screen.blit(preview, (panel_x, panel_y))
    else:
        pygame.draw.rect(
            screen,
            (45, 45, 55),
            (panel_x, panel_y, panel_width, panel_height)
        )
        message = small_font.render(
            "CAMERA OFF",
            True,
            RED
        )
        screen.blit(
            message,
            (
                panel_x + 25,
                panel_y + panel_height // 2 - 8
            )
        )

    pygame.draw.rect(
        screen,
        WHITE,
        (panel_x, panel_y, panel_width, panel_height),
        2,
        border_radius=4
    )

    label = small_font.render(
        f"HAND: {gesture_label}",
        True,
        GREEN if gesture_label not in ("NO HAND", "UNKNOWN", "CAMERA OFF", "CAMERA ERROR") else WHITE
    )
    screen.blit(label, (panel_x - 2, panel_y + panel_height + 8))


# ==========================================
# 7. DRAW BACKGROUND
# ==========================================

def draw_background():

    screen.fill(SKY)

    # Grass
    pygame.draw.rect(
        screen,
        GRASS,
        (0, 230, WIDTH, HEIGHT - 230)
    )

    # Distant buildings
    for i in range(12):

        bx = i * 95
        bh = 45 + (i * 31 % 75)

        pygame.draw.rect(
            screen,
            (110, 120, 130),
            (bx, 230 - bh, 65, bh)
        )

        # Building windows
        for wy in range(230 - bh + 10, 220, 20):

            pygame.draw.rect(
                screen,
                (220, 215, 150),
                (bx + 10, wy, 8, 8)
            )


# ==========================================
# 8. DRAW ROAD
# ==========================================

def draw_road():

    pygame.draw.polygon(
        screen,
        ROAD,
        [
            (WIDTH // 2 - 65, 230),
            (WIDTH // 2 + 65, 230),
            (WIDTH - 70, HEIGHT),
            (70, HEIGHT)
        ]
    )

    # Road borders
    pygame.draw.line(
        screen, WHITE,
        (435, 230), (70, HEIGHT), 6
    )

    pygame.draw.line(
        screen, WHITE,
        (565, 230), (930, HEIGHT), 6
    )

    # Moving lane markings
    for i in range(10):

        y = 250 + ((i * 85 + road_position) % 450)

        progress = (y - 230) / (HEIGHT - 230)

        half_width = 65 + progress * 365
        line_height = 10 + progress * 24

        for lane in [-1, 1]:

            x = WIDTH // 2 + lane * half_width / 3

            pygame.draw.rect(
                screen,
                YELLOW,
                (
                    int(x - 3),
                    int(y),
                    6,
                    int(line_height)
                )
            )


# ==========================================
# 9. DRAW PLAYER CAR
# ==========================================

def draw_player_car(x, y):

    # Car shadow
    pygame.draw.ellipse(
        screen,
        DARK,
        (x - 55, y + 65, 110, 25)
    )

    # Wheels
    pygame.draw.rect(
        screen, DARK,
        (x - 57, y + 15, 18, 55),
        border_radius=5
    )

    pygame.draw.rect(
        screen, DARK,
        (x + 39, y + 15, 18, 55),
        border_radius=5
    )

    # Car body
    pygame.draw.polygon(
        screen,
        BLUE,
        [
            (x - 48, y + 65),
            (x - 55, y + 20),
            (x - 35, y - 15),
            (x - 22, y - 35),
            (x + 22, y - 35),
            (x + 35, y - 15),
            (x + 55, y + 20),
            (x + 48, y + 65)
        ]
    )

    # Rear windshield
    pygame.draw.polygon(
        screen,
        (100, 185, 230),
        [
            (x - 31, y + 12),
            (x - 22, y - 27),
            (x + 22, y - 27),
            (x + 31, y + 12)
        ]
    )

    # Rear lights
    pygame.draw.rect(
        screen, RED,
        (x - 43, y + 38, 15, 15),
        border_radius=4
    )

    pygame.draw.rect(
        screen, RED,
        (x + 28, y + 38, 15, 15),
        border_radius=4
    )


# ==========================================
# 10. DRAW TRAFFIC CARS
# ==========================================

def draw_traffic_car(x, y, scale, color):

    width = max(5, int(45 * scale))
    height = max(8, int(75 * scale))

    # Shadow
    pygame.draw.ellipse(
        screen,
        DARK,
        (
            x - width // 2,
            y + height - 4,
            width,
            max(3, int(10 * scale))
        )
    )

    # Wheels
    pygame.draw.rect(
        screen,
        DARK,
        (
            x - width // 2 - 3,
            y + height // 4,
            max(4, int(7 * scale)),
            height // 2
        )
    )

    pygame.draw.rect(
        screen,
        DARK,
        (
            x + width // 2 - 3,
            y + height // 4,
            max(4, int(7 * scale)),
            height // 2
        )
    )

    # Body
    pygame.draw.rect(
        screen,
        color,
        (x - width // 2, y, width, height),
        border_radius=max(2, int(7 * scale))
    )

    # Rear windshield
    pygame.draw.rect(
        screen,
        (120, 190, 225),
        (
            x - width // 2 + max(2, int(5 * scale)),
            y + max(2, int(10 * scale)),
            max(3, width - int(10 * scale)),
            max(3, int(height * 0.3))
        ),
        border_radius=3
    )

    # Rear lights
    pygame.draw.rect(
        screen,
        RED,
        (
            x - width // 2 + 2,
            y + height - 10,
            max(3, int(7 * scale)),
            max(3, int(6 * scale))
        )
    )

    pygame.draw.rect(
        screen,
        RED,
        (
            x + width // 2 - max(5, int(9 * scale)),
            y + height - 10,
            max(3, int(7 * scale)),
            max(3, int(6 * scale))
        )
    )


# ==========================================
# 11. DRAW TREES
# ==========================================

def draw_tree(x, y, scale):

    trunk_width = max(3, int(8 * scale))
    trunk_height = max(5, int(35 * scale))
    crown_size = max(8, int(25 * scale))

    # Tree trunk
    pygame.draw.rect(
        screen,
        (105, 65, 35),
        (
            x - trunk_width // 2,
            y,
            trunk_width,
            trunk_height
        )
    )

    # Tree leaves
    pygame.draw.circle(
        screen,
        (20, 100, 35),
        (x, y - crown_size // 2),
        crown_size
    )

    pygame.draw.circle(
        screen,
        (35, 135, 45),
        (x - crown_size // 3, y - crown_size),
        crown_size // 2
    )


# ==========================================
# 12. DRAW STREETLIGHTS
# ==========================================

def draw_streetlight(x, y, scale):

    pole_height = max(12, int(100 * scale))
    pole_width = max(2, int(4 * scale))

    # Light pole
    pygame.draw.line(
        screen,
        (65, 65, 65),
        (x, y),
        (x, y - pole_height),
        pole_width
    )

    # Light arm
    pygame.draw.line(
        screen,
        (65, 65, 65),
        (x, y - pole_height),
        (x + int(20 * scale), y - pole_height),
        pole_width
    )

    # Lamp
    pygame.draw.circle(
        screen,
        (255, 240, 150),
        (x + int(20 * scale), y - pole_height),
        max(3, int(7 * scale))
    )


# ==========================================
# 13. UPDATE ROADSIDE SCENERY
# ==========================================

def update_scenery():

    global scenery_objects

    # Spawn new scenery
    if len(scenery_objects) < 16:

        if random.randint(1, 10) == 1:

            side = random.choice([-1, 1])

            scenery_objects.append({
                "side": side,
                "progress": 0.05,
                "type": random.choice([
                    "tree",
                    "tree",
                    "light"
                ])
            })

    # Move scenery
    for obj in scenery_objects[:]:

        obj["progress"] += 0.004 * (game_speed / 7)

        progress = obj["progress"]

        y = int(230 + progress * 450)

        road_half_width = 65 + progress * 365

        x = int(
            WIDTH // 2
            + obj["side"] * (
                road_half_width + 30 + progress * 35
            )
        )

        scale = 0.3 + progress * 1.3

        # Draw correct object
        if obj["type"] == "tree":

            draw_tree(x, y, scale)

        else:

            draw_streetlight(x, y, scale)

        # Remove scenery after passing
        if progress > 1.2:

            scenery_objects.remove(obj)


# ==========================================
# 14. DRAW GAME HUD
# ==========================================

def draw_hud():

    pygame.draw.rect(
        screen,
        (20, 25, 35),
        (0, 0, WIDTH, 75)
    )

    draw_text(
        "GESTUREDRIVE AI",
        25, 20
    )

    draw_text(
        f"SPEED: {game_speed * 15} KM/H",
        390, 20, GREEN
    )

    draw_text(
        f"DISTANCE: {distance} m",
        750, 20
    )


# ==========================================
# 15. GAME OVER SCREEN
# ==========================================

def show_game_over():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 180))

    screen.blit(overlay, (0, 0))

    title = large_font.render(
        "CRASHED!",
        True,
        RED
    )

    screen.blit(
        title,
        (
            WIDTH // 2 - title.get_width() // 2,
            260
        )
    )

    message = font.render(
        f"Distance: {distance} m",
        True,
        WHITE
    )

    screen.blit(
        message,
        (
            WIDTH // 2 - message.get_width() // 2,
            340
        )
    )

    restart = font.render(
        "Press R to Restart | ESC to Exit",
        True,
        WHITE
    )

    screen.blit(
        restart,
        (
            WIDTH // 2 - restart.get_width() // 2,
            410
        )
    )


# ==========================================
# 16. RESET GAME
# ==========================================

def reset_game():

    global car_x
    global traffic_cars
    global scenery_objects
    global distance
    global game_speed
    global score
    global game_over
    global road_position

    car_x = WIDTH // 2

    traffic_cars = []
    scenery_objects = []

    distance = 0
    score = 0
    game_speed = 7
    road_position = 0

    game_over = False


# ==========================================
# 17. MAIN GAME LOOP
# ==========================================

running = True

while running:

    # Read webcam and detect the current hand gesture.
    camera_surface, current_gesture, palm_x = read_webcam()

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.KEYDOWN:

            if game_over and event.key == pygame.K_r:

                reset_game()

            if event.key == pygame.K_ESCAPE:

                running = False

    if not game_over:

        keys = pygame.key.get_pressed()

        # GESTURE-BASED STEERING
        if steering_enabled and palm_x is not None:
            offset = palm_x - 0.5

            if abs(offset) < steering_dead_zone:
                offset = 0

            target_movement = offset * steering_sensitivity
            car_x += target_movement * steering_smoothing

        else:
            if keys[pygame.K_LEFT]:
                car_x -= car_speed

            if keys[pygame.K_RIGHT]:
                car_x += car_speed

        car_x = max(
            140,
            min(car_x, 860)
        )

        # Road movement
        road_position = (
            road_position + game_speed
        ) % 450

        # Distance
        distance += 1

        # Draw environment
        draw_background()

        # Draw scenery
        update_scenery()

        # Draw road
        draw_road()

        # ==================================
        # SPAWN TRAFFIC
        # ==================================

        if len(traffic_cars) < 4:

            if random.randint(1, 35) == 1:

                lane = random.choice([-1, 0, 1])

                traffic_cars.append({
                    "lane": lane,
                    "progress": 0.05,
                    "color": random.choice(traffic_colors)
                })

        # ==================================
        # MOVE TRAFFIC
        # ==================================

        for car in traffic_cars[:]:

            car["progress"] += (
                0.004 * (game_speed / 7)
            )

            progress = car["progress"]

            y = int(230 + progress * 450)

            road_half_width = (
                65 + progress * 365
            )

            x = int(
                WIDTH // 2
                + car["lane"] * road_half_width / 3
            )

            scale = 0.3 + progress * 0.9

            draw_traffic_car(
                x,
                y,
                scale,
                car["color"]
            )

            # Collision detection
            if progress > 0.75:

                if (
                    abs(x - car_x) < 65
                    and abs(y - car_y) < 85
                ):

                    game_over = True

            # Remove cars after passing
            if progress > 1.1:

                traffic_cars.remove(car)

                if not game_over:

                    score += 10

        # ==================================
        # DRAW PLAYER
        # ==================================

        draw_player_car(
            car_x,
            car_y
        )

        # HUD and live webcam preview
        draw_hud()
        draw_camera_panel(camera_surface, current_gesture)

        pygame.display.flip()

        clock.tick(60)

    else:

        show_game_over()
        draw_camera_panel(camera_surface, current_gesture)

        pygame.display.flip()

        clock.tick(60)


# ==========================================
# 18. EXIT GAME
# ==========================================

camera.release()
hands.close()
cv2.destroyAllWindows()

pygame.quit()
sys.exit()




