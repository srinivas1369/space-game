import pygame
import pymunk
import math

pygame.init()
WIDTH, HEIGHT = 1200, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simple Game")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 100, 255)
RED = (200, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
DARK_BG = (30, 30, 30)

font = pygame.font.SysFont('arial', 36)
small_font = pygame.font.SysFont('arial', 24)

space = pymunk.Space()
space.gravity = (0, 0)
space.damping = 0.975
space.iterations = 20

static_lines = [
    pymunk.Segment(space.static_body, (0, 0), (WIDTH, 0), 1),
    pymunk.Segment(space.static_body, (0, HEIGHT), (WIDTH, HEIGHT), 1),
    pymunk.Segment(space.static_body, (0, 0), (0, HEIGHT), 1),
    pymunk.Segment(space.static_body, (WIDTH, 0), (WIDTH, HEIGHT), 1)
]
for line in static_lines:
    line.elasticity = 1.0
    line.friction = 0.5
space.add(*static_lines)

clock = pygame.time.Clock()

# Ball setup
ball_body = pymunk.Body(2, pymunk.moment_for_circle(2, 0, 11))
ball_body.position = (1000, 200)
normal_speed = 300
ball_shape = pymunk.Circle(ball_body, 11)  # Fixed: Correct radius argument
ball_shape.elasticity = 0.95
ball_shape.friction = 0.3
ball_shape.collision_type = 0
space.add(ball_body, ball_shape)
ball_body.velocity = (150, 120)
max_speed = 500

# Paddle setup
player_x, player_y = 1000, 300
paddle_body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
paddle_body.position = (player_x, player_y)

stick_width = 10
stick_height = 170
stick_offset_y = 35

left_stick = pymunk.Poly.create_box(paddle_body, (stick_width, stick_height), radius=1)  # Added radius for smoothing
left_stick.offset = (0, 0)

left_stick.elasticity = 0.95
left_stick.friction = 0.3
left_stick.collision_type = 1

space.add(paddle_body, left_stick)

# Rotation variables
rotating = False
rotation_start_time = 0
rotation_duration = 0.3
rotation_phase = 0
rotation_direction = 1

# Boost variables
boost_active = False
boost_cooldown = 5.0
boost_start_time = -boost_cooldown
normal_paddle_speed = 200
boost_speed = 300

start = False
end = True
usage = 'start'

button_rect = pygame.Rect(WIDTH // 2 - 60, 100, 120, 50)

def lerp(start, end, t):
    return start + (end - start) * t

running = True
while running:
    dt = clock.tick(60) / 1000  # Fixed: Corrected syntax
    substeps = 5
    sub_dt = dt / substeps

    if end:
        player_x, player_y = 1000, 300
        ball_body.position = (400, 200)
        ball_body.velocity = (150, 120)
        paddle_body.position = (player_x, player_y)
        paddle_body.angle = 0
        paddle_body.velocity = (0, 0)
        rotating = False
        rotation_phase = 0
        boost_active = False

    screen.fill(DARK_BG)
    try:
        image = pygame.image.load("imgame1.png")
        image = pygame.transform.scale(image, (WIDTH, HEIGHT))
        screen.blit(image, (0, 0))
    except pygame.error as e:
        print(f"Failed to load background image: {e}")

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and not start:
            if button_rect.collidepoint(event.pos):
                start = True
                end = False

    if not start:
        mouse_pos = pygame.mouse.get_pos()
        hover = button_rect.collidepoint(mouse_pos)
        button_color = (220, 50, 50) if hover else (180, 0, 0)
        pygame.draw.rect(screen, button_color, button_rect, border_radius=12)

        text_surface = font.render(usage.upper(), True, WHITE)
        text_rect = text_surface.get_rect(center=button_rect.center)
        screen.blit(text_surface, text_rect)

    if start:
        current_time = pygame.time.get_ticks() / 1000
        keys = pygame.key.get_pressed()

        # Boost logic
        if keys[pygame.K_SPACE]:
            if not boost_active and (current_time - boost_start_time >= boost_cooldown):
                boost_active = True
        else:
            if boost_active:
                boost_active = False
                boost_start_time = current_time

        # Paddle movement
        speed = boost_speed if boost_active else normal_paddle_speed
        paddle_velocity = [0, 0]
        if keys[pygame.K_LEFT]:
            paddle_velocity[0] -= speed
        if keys[pygame.K_RIGHT]:
            paddle_velocity[0] += speed
        if keys[pygame.K_UP]:
            paddle_velocity[1] -= speed
        if keys[pygame.K_DOWN]:
            paddle_velocity[1] += speed

        # Update player position
        player_x += paddle_velocity[0] * dt
        player_y += paddle_velocity[1] * dt

        # Rotation controls
        if not rotating:
            if keys[pygame.K_TAB]:
                if keys[pygame.K_LEFT]:
                    rotating = True
                    rotation_direction = -1
                    rotation_start_time = current_time
                    rotation_phase = 1
                elif keys[pygame.K_RIGHT]:
                    rotating = True
                    rotation_direction = 1
                    rotation_start_time = current_time
                    rotation_phase = 1

        # Handle rotation animation
        if rotating:
            elapsed = current_time - rotation_start_time
            if rotation_phase == 1:
                t = min(elapsed / rotation_duration, 1)
                paddle_body.angle = lerp(0, rotation_direction * (math.pi / 2), t)
                if t >= 1:
                    rotation_phase = 2
                    rotation_start_time = current_time
            elif rotation_phase == 2:
                t = min(elapsed / rotation_duration, 1)
                paddle_body.angle = lerp(rotation_direction * (math.pi / 2), 0, t)
                if t >= 1:
                    paddle_body.angle = 0
                    rotating = False
                    rotation_phase = 0
        else:
            paddle_body.angle = 0

        # Physics substeps
        for _ in range(substeps):
            # Clamp paddle inside screen bounds before each substep
            half_width = 20
            half_height = 80
            player_x = max(half_width, min(WIDTH - half_width, player_x))
            player_y = max(half_height, min(HEIGHT - half_height, player_y))
            paddle_body.position = (player_x, player_y)
            paddle_body.velocity = paddle_velocity
            space.step(sub_dt)

        # Draw boost bar
        boost_bar_width = 60
        boost_bar_height = 10
        boost_bar_x = player_x - boost_bar_width / 2
        boost_bar_y = player_y - stick_height - 20
        pygame.draw.rect(screen, BLACK, (boost_bar_x, boost_bar_y, boost_bar_width, boost_bar_height), 2)

        if boost_active:
            fill_color = YELLOW
            fill_width = boost_bar_width
        else:
            fill_color = RED
            elapsed_cooldown = current_time - boost_start_time
            if elapsed_cooldown < boost_cooldown:
                fill_width = boost_bar_width * (elapsed_cooldown / boost_cooldown)
            else:
                fill_color = GREEN
                fill_width = boost_bar_width

        pygame.draw.rect(screen, fill_color, (boost_bar_x, boost_bar_y, fill_width, boost_bar_height))

        # Draw goal area
        pygame.draw.rect(screen, RED, (0, 200, 50, 300))

        # Draw ball
        ball_pos = int(ball_body.position.x), int(ball_body.position.y)
        pygame.draw.circle(screen, BLUE, ball_pos, 12)

        # Check goal
        if 0 <= ball_pos[0] <= 50 and 200 <= ball_pos[1] <= 500:
            print("Goal!")
            start = False
            end = True
            usage = 'restart'

        # Draw paddle
        paddle_surf = pygame.Surface((stick_width * 3, 100 * 2 + 20), pygame.SRCALPHA)
        center_x = paddle_surf.get_width() // 2
        center_y = paddle_surf.get_height() // 2

        left_rect = pygame.Rect(0, 0, stick_width, 100)
        left_rect.center = (center_x, center_y - stick_offset_y)
        pygame.draw.rect(paddle_surf, WHITE, left_rect)

        right_rect = pygame.Rect(0, 0, stick_width, 100)
        right_rect.center = (center_x, center_y + stick_offset_y)
        pygame.draw.rect(paddle_surf, WHITE, right_rect)

        pygame.draw.circle(paddle_surf, BLACK, (center_x, center_y), 10)

        rotated_paddle = pygame.transform.rotate(paddle_surf, -math.degrees(paddle_body.angle))
        rotated_rect = rotated_paddle.get_rect(center=paddle_body.position)
        screen.blit(rotated_paddle, rotated_rect)

        # Adjust ball speed
        current_speed = ball_body.velocity.length
        if current_speed / normal_speed > 1:
            space.damping = 0.9
            if current_speed / normal_speed > 1.5:
                space.damping = 0.80
                if current_speed / normal_speed > 2:
                    space.damping = 0.75
        else:
            space.damping = 0.975

    pygame.display.flip()

pygame.quit()
