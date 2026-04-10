import pygame
import pymunk
import sys
import math

# ====================== CONFIG ======================
WIDTH, HEIGHT = 900, 900
FPS = 60
MARBLE_RADIUS = 18
START_POS = (220, 680)      # outer entrance
GOAL_CENTER = (450, 450)    # center of labyrinth
TILT_STRENGTH = 1800        # how strong the "gravity" tilt is
# ===================================================

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chartres Labyrinth Marble Maze")
clock = pygame.time.Clock()

# Physics world
space = pymunk.Space()
space.damping = 0.85          # rolling friction feel

# --------------------- MARBLE ---------------------
mass = 1.5
moment = pymunk.moment_for_circle(mass, 0, MARBLE_RADIUS)
marble_body = pymunk.Body(mass, moment)
marble_body.position = START_POS
marble_shape = pymunk.Circle(marble_body, MARBLE_RADIUS)
marble_shape.friction = 0.6
marble_shape.elasticity = 0.4
space.add(marble_body, marble_shape)

# --------------------- WALLS (Chartres-style) ---------------------
# Thick static walls that create the classic winding Chartres path
wall_segments = [
    # Outer square border
    ((80, 80), (820, 80)),
    ((820, 80), (820, 820)),
    ((820, 820), (80, 820)),
    ((80, 820), (80, 80)),

    # Layer 1 (outer path)
    ((120, 120), (780, 120)),
    ((780, 120), (780, 780)),
    ((780, 780), (120, 780)),
    ((120, 780), (120, 160)),

    # Layer 2
    ((160, 160), (740, 160)),
    ((740, 160), (740, 740)),
    ((740, 740), (160, 740)),
    ((160, 740), (160, 200)),

    # Layer 3 + turns to force winding
    ((200, 200), (700, 200)),
    ((700, 200), (700, 700)),
    ((700, 700), (200, 700)),
    ((200, 700), (200, 240)),

    # Layer 4
    ((240, 240), (660, 240)),
    ((660, 240), (660, 660)),
    ((660, 660), (240, 660)),
    ((240, 660), (240, 280)),

    # Inner layers with more turns (approximating Chartres 11-circuit winding)
    ((280, 280), (620, 280)),
    ((620, 280), (620, 620)),
    ((620, 620), (280, 620)),
    ((280, 620), (280, 320)),

    ((320, 320), (580, 320)),
    ((580, 320), (580, 580)),
    ((580, 580), (320, 580)),
    ((320, 580), (320, 360)),

    # Final inner spiral to center
    ((360, 360), (540, 360)),
    ((540, 360), (540, 540)),
    ((540, 540), (360, 540)),
    ((360, 540), (360, 400)),

    # Radial barriers to create the classic turns
    ((400, 120), (400, 280)),
    ((500, 200), (500, 400)),
    ((600, 280), (600, 460)),
    ((300, 620), (460, 620)),
]

walls = []
for a, b in wall_segments:
    body = pymunk.Body(body_type=pymunk.Body.STATIC)
    shape = pymunk.Segment(body, a, b, 18)   # thick walls
    shape.friction = 0.8
    shape.elasticity = 0.2
    space.add(body, shape)
    walls.append((a, b))

# --------------------- MAIN LOOP ---------------------
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Keyboard tilt (arrow keys simulate device tilt)
    keys = pygame.key.get_pressed()
    tilt_x = 0
    tilt_y = 0
    if keys[pygame.K_LEFT]:   tilt_x -= TILT_STRENGTH
    if keys[pygame.K_RIGHT]:  tilt_x += TILT_STRENGTH
    if keys[pygame.K_UP]:     tilt_y -= TILT_STRENGTH
    if keys[pygame.K_DOWN]:   tilt_y += TILT_STRENGTH

    space.gravity = (tilt_x, tilt_y)

    # Step physics
    space.step(1 / FPS)

    # Draw everything
    screen.fill((245, 230, 200))  # parchment / stone background

    # Draw walls (thick dark lines — Chartres stone look)
    for a, b in walls:
        pygame.draw.line(screen, (40, 40, 40), a, b, 28)

    # Draw marble
    x, y = marble_body.position
    pygame.draw.circle(screen, (220, 50, 30), (int(x), int(y)), MARBLE_RADIUS)
    pygame.draw.circle(screen, (255, 220, 100), (int(x), int(y)), MARBLE_RADIUS, 4)  # highlight

    # Goal (glowing center)
    pygame.draw.circle(screen, (50, 220, 80), GOAL_CENTER, 32, 0)

    # Win check
    if math.hypot(x - GOAL_CENTER[0], y - GOAL_CENTER[1]) < 35:
        print("🎉 YOU REACHED THE CENTER OF THE CHARTRES LABYRINTH!")
        # Reset marble
        marble_body.position = START_POS
        marble_body.velocity = (0, 0)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()