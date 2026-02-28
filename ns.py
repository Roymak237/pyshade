import pygame
import os

# Initialize Pygame
pygame.init()

# Screen settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Platformer Game")

# Colors
BLUE = (135, 206, 235)  # Sky blue background
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Clock for FPS
clock = pygame.time.Clock()
FPS = 60

# Load player images
image_dir = os.path.join(os.path.dirname(__file__), "py_run")
player_images = []
for i in range(1, 9):
    img_path = os.path.join(image_dir, f"Run_{i}.png")
    if os.path.exists(img_path):
        img = pygame.image.load(img_path).convert_alpha()
        img = pygame.transform.scale(img, (64, 64))
        player_images.append(img)

# If Run.png exists, use it as fallback
fallback_path = os.path.join(image_dir, "Run.png")
if os.path.exists(fallback_path):
    fallback_img = pygame.image.load(fallback_path).convert_alpha()
    fallback_img = pygame.transform.scale(fallback_img, (64, 64))
    if not player_images:
        player_images.append(fallback_img)


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.images = player_images
        self.image = self.images[0] if self.images else pygame.Surface((64, 64))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.velocity_x = 0
        self.velocity_y = 0
        self.speed = 5
        self.jump_power = -15
        self.gravity = 0.8
        self.on_ground = False
        self.animation_frame = 0
        self.animation_speed = 5
        self.frame_counter = 0
        self.facing_right = True

    def update(self, platforms):
        # Horizontal movement
        keys = pygame.key.get_pressed()
        self.velocity_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.velocity_x = -self.speed
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.velocity_x = self.speed
            self.facing_right = True

        # Apply gravity
        self.velocity_y += self.gravity

        # Move horizontally
        self.rect.x += self.velocity_x

        # Check horizontal collisions
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_x > 0:
                    self.rect.right = platform.rect.left
                elif self.velocity_x < 0:
                    self.rect.left = platform.rect.right

        # Move vertically
        self.rect.y += self.velocity_y

        # Check vertical collisions
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.velocity_y = 0
                    self.on_ground = True
                elif self.velocity_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.velocity_y = 0

        # Keep player on screen
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.on_ground = True
            self.velocity_y = 0

        # Animation
        if abs(self.velocity_x) > 0:
            self.frame_counter += 1
            if self.frame_counter >= self.animation_speed:
                self.frame_counter = 0
                self.animation_frame = (self.animation_frame + 1) % len(self.images)
            self.image = self.images[self.animation_frame]
            # Flip image if facing left
            if not self.facing_right:
                self.image = pygame.transform.flip(self.images[self.animation_frame], True, False)
        else:
            self.image = self.images[0] if self.images else self.image
            if not self.facing_right:
                self.image = pygame.transform.flip(self.image, True, False)

    def jump(self):
        if self.on_ground:
            self.velocity_y = self.jump_power


class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, color=(139, 90, 43)):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


# Create sprite groups
all_sprites = pygame.sprite.Group()
platforms = pygame.sprite.Group()

# Create player
player = Player(100, SCREEN_HEIGHT - 150)
all_sprites.add(player)

# Create platforms
platform_data = [
    (0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40),      # Ground
    (200, 450, 200, 20),                            # Platform 1
    (500, 350, 200, 20),                            # Platform 2
    (100, 250, 200, 20),                            # Platform 3
    (400, 150, 150, 20),                            # Platform 4
]

for x, y, w, h in platform_data:
    platform = Platform(x, y, w, h)
    all_sprites.add(platform)
    platforms.add(platform)

# Game loop
running = True
while running:
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_w:
                player.jump()
        if event.type == pygame.KEYUP:
            pass

    # Update
    player.update(platforms)

    # Draw
    screen.fill(BLUE)
    all_sprites.draw(screen)

    # Update display
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
