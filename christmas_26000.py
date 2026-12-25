import pygame
import random
import math
import sys

# =====================================
# CHRISTMAS 26000 - 3D PARTICLE TREE
# =====================================

pygame.init()

W, H = 900, 900
FPS = 45
COUNT = 26000

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("CHRISTMAS 26000 - Particle Simulation")
clock = pygame.time.Clock()

CX, CY = W // 2, 475

random.seed(26000)

GOLD = (255, 194, 90)
GREEN = (45, 190, 105)
PALE = (255, 230, 170)
BG = (3, 7, 13)

font = pygame.font.SysFont("segoeui", 15)
title_font = pygame.font.SysFont("georgia", 29, bold=True)
number_font = pygame.font.SysFont("georgia", 46, bold=True)

# =====================================
# CREATE 3D TREE PARTICLES
# =====================================

particles = []

TREE_HEIGHT = 450
TREE_RADIUS = 245
CAMERA = 850

for i in range(COUNT):

    u = random.random()

    y = (u - 0.5) * TREE_HEIGHT

    # Eight levels of branches
    tier = min(7, int(u * 8))
    local = u * 8 - tier

    # Branch shape
    branch_shape = 0.65 + 0.35 * math.sin(
        local * math.pi
    )

    radius = TREE_RADIUS * u * branch_shape

    radius *= math.sqrt(random.random())

    angle = random.uniform(0, math.tau)

    x = math.cos(angle) * radius
    z = math.sin(angle) * radius * 0.85

    # Branch needles
    direction = angle + random.uniform(-0.5, 0.5)

    length = random.uniform(5, 16)

    dx = math.cos(direction)
    dz = math.sin(direction)

    # Green and golden particles
    choice = random.random()

    if choice < 0.58:
        color = (
            random.randint(25, 75),
            random.randint(130, 220),
            random.randint(65, 120)
        )

    elif choice < 0.93:
        color = (
            random.randint(190, 255),
            random.randint(140, 210),
            random.randint(45, 100)
        )

    else:
        color = PALE

    # Initial position outside tree
    a = random.uniform(0, math.tau)
    r = random.uniform(300, 550)

    sx = math.cos(a) * r
    sz = math.sin(a) * r
    sy = random.uniform(-450, 450)

    delay = random.random() * 0.3
    phase = random.uniform(0, math.tau)

    particles.append({
        "target": (x, y, z),
        "start": (sx, sy, sz),
        "color": color,
        "direction": (dx, dz),
        "length": length,
        "delay": delay,
        "phase": phase
    })


# =====================================
# BACKGROUND
# =====================================

stars = []

for i in range(180):
    stars.append((
        random.randint(0, W),
        random.randint(50, H - 60),
        random.choice([1, 1, 1, 2])
    ))


snow = []

for i in range(160):
    snow.append([
        random.randint(0, W),
        random.randint(0, H),
        random.uniform(0.5, 2)
    ])


def background():

    screen.fill(BG)

    for x, y, r in stars:
        pygame.draw.circle(
            screen,
            (75, 95, 100),
            (x, y),
            r
        )

    for s in snow:

        s[1] += s[2]

        if s[1] > H:
            s[1] = 0
            s[0] = random.randint(0, W)

        pygame.draw.circle(
            screen,
            (130, 155, 165),
            (int(s[0]), int(s[1])),
            1
        )


# =====================================
# 3D PROJECTION
# =====================================

def project(x, y, z, rotation):

    xr = x * math.cos(rotation) - z * math.sin(rotation)

    zr = x * math.sin(rotation) + z * math.cos(rotation)

    depth = CAMERA + zr

    scale = CAMERA / max(200, depth)

    px = CX + xr * scale
    py = CY + y * scale

    return int(px), int(py), scale, depth


# =====================================
# STAR
# =====================================

def draw_star(x, y, radius):

    points = []

    for i in range(10):

        angle = -math.pi / 2 + i * math.pi / 5

        r = radius if i % 2 == 0 else radius * 0.43

        points.append((
            x + math.cos(angle) * r,
            y + math.sin(angle) * r
        ))

    pygame.draw.polygon(
        screen,
        PALE,
        points
    )


# =====================================
# ANIMATION
# =====================================

start_time = pygame.time.get_ticks()

rotation = 0

running = True

while running:

    clock.tick(FPS)

    current_time = pygame.time.get_ticks()

    elapsed = (current_time - start_time) / 1000

    formation = min(1, elapsed / 12)

    formed = int(COUNT * formation)

    rotation += 0.003

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_SPACE:
                start_time = pygame.time.get_ticks()
                rotation = 0

    background()

    # Tree atmosphere
    glow = pygame.Surface((W, H), pygame.SRCALPHA)

    pygame.draw.ellipse(
        glow,
        (25, 100, 65, 22),
        (CX - 300, CY - 270, 600, 600)
    )

    screen.blit(glow, (0, 0))

    # Calculate visible particles
    visible = []

    for i in range(formed):

        p = particles[i]

        tx, ty, tz = p["target"]
        sx, sy, sz = p["start"]

        delay = p["delay"]

        local = min(
            1,
            max(0, (formation - delay * 0.55) /
                (1 - delay * 0.55))
        )

        # Smooth movement
        ease = local * local * (3 - 2 * local)

        swirl = (1 - ease) * 75

        phase = p["phase"] + elapsed * 2.0

        x = sx + (tx - sx) * ease
        y = sy + (ty - sy) * ease
        z = sz + (tz - sz) * ease

        # Spiral formation
        x += math.cos(phase) * swirl
        z += math.sin(phase) * swirl
        y += math.sin(phase * 0.7) * swirl * 0.4

        # Natural movement
        x += math.sin(elapsed + p["phase"]) * 1.5
        z += math.cos(elapsed + p["phase"]) * 1.5

        dx, dz = p["direction"]

        length = p["length"]

        ex = x + dx * length
        ez = z + dz * length

        px, py, scale, depth = project(
            x, y, z, rotation
        )

        bx, by, _, _ = project(
            ex, y, ez, rotation
        )

        visible.append((
            depth, px, py, bx, by,
            p["color"], scale
        ))

    # Draw far particles first
    visible.sort(
        key=lambda item: item[0],
        reverse=True
    )

    for depth, px, py, bx, by, color, scale in visible:

        if not (-20 < px < W + 20 and -20 < py < H + 20):
            continue

        thickness = 1 if scale < 1.2 else 2

        pygame.draw.line(
            screen,
            color,
            (px, py),
            (bx, by),
            thickness
        )

        if scale > 1.1 and random.random() < 0.02:

            pygame.draw.circle(
                screen,
                PALE,
                (px, py),
                1
            )

    # Final tree reveal
    if formation > 0.85:

        pygame.draw.rect(
            screen,
            (100, 60, 35),
            (CX - 9, CY + 220, 18, 45)
        )

        draw_star(
            CX,
            CY - 245,
            27
        )

    # =================================
    # INTERFACE
    # =================================

    pygame.draw.rect(
        screen,
        (10, 15, 21),
        (0, 0, W, 55)
    )

    label = font.render(
        "●  PYTHON PARTICLE SIMULATION",
        True,
        (180, 205, 190)
    )

    screen.blit(label, (22, 20))

    heading = title_font.render(
        "MERRY CHRISTMAS",
        True,
        PALE
    )

    screen.blit(
        heading,
        heading.get_rect(center=(CX, 100))
    )

    counter = number_font.render(
        f"{formed:,}",
        True,
        GOLD
    )

    screen.blit(
        counter,
        counter.get_rect(center=(CX, 155))
    )

    total = font.render(
        "/ 26,000 PARTICLES",
        True,
        (180, 185, 165)
    )

    screen.blit(
        total,
        total.get_rect(center=(CX, 195))
    )

    # Progress bar
    pygame.draw.rect(
        screen,
        (35, 50, 45),
        (40, H - 45, W - 80, 5)
    )

    pygame.draw.rect(
        screen,
        (90, 200, 130),
        (40, H - 45, int((W - 80) * formation), 5)
    )

    status = font.render(
        "FORMING 3D CHRISTMAS TREE",
        True,
        GREEN
    )

    screen.blit(
        status,
        status.get_rect(center=(CX, H - 75))
    )

    if formation >= 1:

        footer = font.render(
            "26,000 PARTICLES • ONE CHRISTMAS TREE",
            True,
            PALE
        )

        screen.blit(
            footer,
            footer.get_rect(center=(CX, H - 110))
        )

    pygame.display.flip()


pygame.quit()
sys.exit()
