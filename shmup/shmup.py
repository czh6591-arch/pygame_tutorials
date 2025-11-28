# Shmup game
# Frozen Jam by tgfcoder <https://twitter.com/tgfcoder> licensed under CC-BY-3
# Art from Kenney.nl
import pygame
import random
import math
from os import path

img_dir = path.join(path.dirname(__file__), 'img')
snd_dir = path.join(path.dirname(__file__), 'snd')

WIDTH = 480
HEIGHT = 600
FPS = 60
POWERUP_TIME = 5000

# define colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# initialize pygame and create window
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Shmup!")
clock = pygame.time.Clock()

font_name = pygame.font.match_font('arial')
def draw_text(surf, text, size, x, y):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surf.blit(text_surface, text_rect)

def newmob(target=None):
    m = Mob()
    m.target = target
    all_sprites.add(m)
    mobs.add(m)

def draw_shield_bar(surf, x, y, pct):
    if pct < 0:
        pct = 0
    BAR_LENGTH = 100
    BAR_HEIGHT = 10
    fill = (min(pct, 100) / 100) * BAR_LENGTH
    outline_rect = pygame.Rect(x, y, BAR_LENGTH, BAR_HEIGHT)
    fill_rect = pygame.Rect(x, y, fill, BAR_HEIGHT)
    pygame.draw.rect(surf, GREEN, fill_rect)
    pygame.draw.rect(surf, WHITE, outline_rect, 2)

def draw_lives(surf, x, y, lives, img):
    for i in range(lives):
        img_rect = img.get_rect()
        img_rect.x = x + 30 * i
        img_rect.y = y
        surf.blit(img, img_rect)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.transform.scale(player_img, (50, 38))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.radius = 20
        # pygame.draw.circle(self.image, RED, self.rect.center, self.radius)
        self.rect.centerx = WIDTH / 2
        self.rect.bottom = HEIGHT - 10
        self.speedx = 0
        self.shield = 100
        self.shoot_delay = 250
        self.last_shot = pygame.time.get_ticks()
        self.lives = 3
        self.hidden = False
        self.hide_timer = pygame.time.get_ticks()
        self.power = 1
        self.power_time = pygame.time.get_ticks()
        
        # Skill system variables
        self.skills = {
            'dash': {'cooldown': 5000, 'last_used': 0, 'active': False},
            'freeze': {'cooldown': 10000, 'last_used': 0, 'active': False},
            'shield': {'cooldown': 8000, 'last_used': 0, 'active': False}
        }
        self.skill_panel_open = False
        self.selected_skill = None
        self.skill_active_time = 0
        self.skill_duration = 3000  # Duration for freeze and shield skills

    def update(self):
        # timeout for powerups
        if self.power >= 2 and pygame.time.get_ticks() - self.power_time > POWERUP_TIME:
            self.power -= 1
            self.power_time = pygame.time.get_ticks()

        # unhide if hidden
        if self.hidden and pygame.time.get_ticks() - self.hide_timer > 1000:
            self.hidden = False
            self.rect.centerx = WIDTH / 2
            self.rect.bottom = HEIGHT - 10
            
        # Check for skill timeout
        now = pygame.time.get_ticks()
        for skill in self.skills.values():
            if skill['active'] and now - self.skill_active_time > self.skill_duration:
                skill['active'] = False

        # Handle skill panel
        keystate = pygame.key.get_pressed()
        if keystate[pygame.K_q]:
            self.skill_panel_open = not self.skill_panel_open
            if not self.skill_panel_open:
                self.selected_skill = None
                
        # Skill selection
        if self.skill_panel_open:
            if keystate[pygame.K_1]:
                self.use_skill('dash')
            elif keystate[pygame.K_2]:
                self.use_skill('freeze')
            elif keystate[pygame.K_3]:
                self.use_skill('shield')

        self.speedx = 0
        if not self.skill_panel_open:
            if keystate[pygame.K_LEFT]:
                self.speedx = -8
            if keystate[pygame.K_RIGHT]:
                self.speedx = 8
            if keystate[pygame.K_SPACE]:
                self.shoot()
        self.rect.x += self.speedx
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0
            
    def use_skill(self, skill_name):
        # Check if skill is available (not on cooldown)
        now = pygame.time.get_ticks()
        if now - self.skills[skill_name]['last_used'] > self.skills[skill_name]['cooldown']:
            # Deactivate any active skill
            for skill in self.skills.values():
                skill['active'] = False
            
            # Activate the selected skill
            self.skills[skill_name]['active'] = True
            self.skills[skill_name]['last_used'] = now
            self.skill_active_time = now
            
            # Execute skill effect
            if skill_name == 'dash':
                # Dash: move player 100 pixels to the right
                self.rect.centerx += 100
                if self.rect.right > WIDTH:
                    self.rect.right = WIDTH
            elif skill_name == 'freeze':
                # Freeze: slow down all mobs
                for mob in mobs:
                    mob.speedx *= 0.2
                    mob.speedy *= 0.2
            elif skill_name == 'shield':
                # Shield: make player invincible
                self.shield = 1000  # Set to high value to indicate invincibility

    def powerup(self):
        self.power += 1
        self.power_time = pygame.time.get_ticks()

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            if self.power == 1:
                bullet = Bullet(self.rect.centerx, self.rect.top)
                all_sprites.add(bullet)
                bullets.add(bullet)
                shoot_sound.play()
            if self.power >= 2:
                bullet1 = Bullet(self.rect.left, self.rect.centery)
                bullet2 = Bullet(self.rect.right, self.rect.centery)
                all_sprites.add(bullet1)
                all_sprites.add(bullet2)
                bullets.add(bullet1)
                bullets.add(bullet2)
                shoot_sound.play()

    def hide(self):
        # hide the player temporarily
        self.hidden = True
        self.hide_timer = pygame.time.get_ticks()
        self.rect.center = (WIDTH / 2, HEIGHT + 200)

class Mob(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        # Create a simple rectangle instead of using image to ensure visibility
        self.image = pygame.Surface((50, 50))
        self.image.fill(RED)
        self.image_orig = self.image.copy()
        self.rect = self.image.get_rect()
        self.radius = int(self.rect.width * .85 / 2)
        # pygame.draw.circle(self.image, RED, self.rect.center, self.radius)
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.bottom = random.randrange(-80, -20)
        self.speedy = random.randrange(1, 8)
        self.speedx = random.randrange(-3, 3)
        self.rot = 0
        self.rot_speed = random.randrange(-8, 8)
        self.last_update = pygame.time.get_ticks()
        
        # AI behavior variables
        self.behavior = 'patrol'  # patrol, chase, evade
        self.target = None  # Target for chase/evade
        self.patrol_point = (random.randrange(WIDTH), random.randrange(HEIGHT))
        self.ai_update_time = pygame.time.get_ticks()
        self.ai_update_interval = 1000  # Update AI every 1 second
        self.continuous_hits = 0  # Track continuous hits from player

    def rotate(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > 50:
            self.last_update = now
            self.rot = (self.rot + self.rot_speed) % 360
            new_image = pygame.transform.rotate(self.image_orig, self.rot)
            old_center = self.rect.center
            self.image = new_image
            self.rect = self.image.get_rect()
            self.rect.center = old_center

    def update(self):
        self.rotate()
        
        # Update AI behavior every 1 second
        now = pygame.time.get_ticks()
        if now - self.ai_update_time > self.ai_update_interval:
            self.ai_update_time = now
            self.update_behavior()
            
        # Execute current behavior
        if self.behavior == 'patrol':
            self.patrol()
        elif self.behavior == 'chase':
            self.chase()
        elif self.behavior == 'evade':
            self.evade()
            
        # Screen wrapping
        if self.rect.top > HEIGHT + 10:
            self.rect.bottom = random.randrange(-100, -40)
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.speedy = random.randrange(1, 8)
        if self.rect.left < -100:
            self.rect.right = WIDTH + 100
        if self.rect.right > WIDTH + 100:
            self.rect.left = -100
            
    def update_behavior(self):
        # Behavior switching logic
        if self.target:  # Ensure target is available
            player_shield = self.target.shield
            
            # Check if continuous hits trigger evade mode
            if self.continuous_hits >= 3:
                self.behavior = 'evade'
                self.continuous_hits = 0  # Reset after entering evade
            else:
                # Determine behavior based on player shield
                if player_shield > 60:
                    # Player has high shield, enemies attack more
                    self.behavior = 'chase'
                elif player_shield < 30:
                    # Player has low shield, enemies surround more
                    self.behavior = 'patrol'
                else:
                    # Random behavior in middle range
                    self.behavior = random.choice(['patrol', 'chase'])
        
    def patrol(self):
        # Patrol behavior: move towards patrol point, then pick new one when close
        # When player shield is low, patrol points cluster around player
        if self.target and self.target.shield < 30:
            # Surround behavior: patrol points around player
            angle = random.uniform(0, 2 * 3.14159)
            radius = random.randrange(100, 200)
            target_x = self.target.rect.centerx + radius * math.cos(angle)
            target_y = self.target.rect.centery + radius * math.sin(angle)
            self.patrol_point = (target_x, target_y)
        else:
            # Regular patrol: random points
            self.patrol_point = (random.randrange(WIDTH), random.randrange(HEIGHT//2))
            
        dx = self.patrol_point[0] - self.rect.centerx
        dy = self.patrol_point[1] - self.rect.centery
        distance = (dx**2 + dy**2)**0.5
        
        if distance < 50:
            # Pick new patrol point when close
            if self.target and self.target.shield < 30:
                angle = random.uniform(0, 2 * 3.14159)
                radius = random.randrange(100, 200)
                target_x = self.target.rect.centerx + radius * math.cos(angle)
                target_y = self.target.rect.centery + radius * math.sin(angle)
                self.patrol_point = (target_x, target_y)
            else:
                self.patrol_point = (random.randrange(WIDTH), random.randrange(HEIGHT//2))
        else:
            # Normalize direction
            if distance != 0:
                dx /= distance
                dy /= distance
            
            # Move towards patrol point
            self.speedx = dx * 3
            self.speedy = dy * 3
            
    def chase(self):
        # Chase behavior: move towards target (player)
        if self.target:
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            distance = (dx**2 + dy**2)**0.5
            
            if distance != 0:
                dx /= distance
                dy /= distance
            
            # Move towards target
            self.speedx = dx * 5
            self.speedy = dy * 5
            
    def evade(self):
        # Evade behavior: move away from target (player)
        if self.target:
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            distance = (dx**2 + dy**2)**0.5
            
            if distance != 0:
                dx /= distance
                dy /= distance
            
            # Move away from target
            self.speedx = -dx * 6
            self.speedy = -dy * 6

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = bullet_img
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.centerx = x
        self.speedy = -10

    def update(self):
        self.rect.y += self.speedy
        # kill if it moves off the top of the screen
        if self.rect.bottom < 0:
            self.kill()

class Pow(pygame.sprite.Sprite):
    def __init__(self, center):
        pygame.sprite.Sprite.__init__(self)
        self.type = random.choice(['shield', 'gun'])
        self.image = powerup_images[self.type]
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.speedy = 5

    def update(self):
        self.rect.y += self.speedy
        # kill if it moves off the top of the screen
        if self.rect.top > HEIGHT:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, size):
        pygame.sprite.Sprite.__init__(self)
        self.size = size
        self.image = explosion_anim[self.size][0]
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.frame = 0
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 75

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.frame += 1
            if self.frame == len(explosion_anim[self.size]):
                self.kill()
            else:
                center = self.rect.center
                self.image = explosion_anim[self.size][self.frame]
                self.rect = self.image.get_rect()
                self.rect.center = center

def show_go_screen():
    screen.blit(background, background_rect)
    draw_text(screen, "SHMUP!", 64, WIDTH / 2, HEIGHT / 4)
    draw_text(screen, "Arrow keys move, Space to fire", 22,
              WIDTH / 2, HEIGHT / 2)
    draw_text(screen, "Press a key to begin", 18, WIDTH / 2, HEIGHT * 3 / 4)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
            if event.type == pygame.KEYUP:
                waiting = False

# Load all game graphics
background = pygame.image.load(path.join(img_dir, "starfield.png")).convert()
background_rect = background.get_rect()
player_img = pygame.image.load(path.join(img_dir, "playerShip1_orange.png")).convert()
player_mini_img = pygame.transform.scale(player_img, (25, 19))
player_mini_img.set_colorkey(BLACK)
bullet_img = pygame.image.load(path.join(img_dir, "laserRed16.png")).convert()
meteor_images = []
meteor_list = ['meteorBrown_big1.png', 'meteorBrown_med1.png', 'meteorBrown_med1.png',
               'meteorBrown_med3.png', 'meteorBrown_small1.png', 'meteorBrown_small2.png',
               'meteorBrown_tiny1.png']
for img in meteor_list:
    meteor_images.append(pygame.image.load(path.join(img_dir, img)).convert())
explosion_anim = {}
explosion_anim['lg'] = []
explosion_anim['sm'] = []
explosion_anim['player'] = []
for i in range(9):
    filename = 'regularExplosion0{}.png'.format(i)
    img = pygame.image.load(path.join(img_dir, filename)).convert()
    img.set_colorkey(BLACK)
    img_lg = pygame.transform.scale(img, (75, 75))
    explosion_anim['lg'].append(img_lg)
    img_sm = pygame.transform.scale(img, (32, 32))
    explosion_anim['sm'].append(img_sm)
    filename = 'sonicExplosion0{}.png'.format(i)
    img = pygame.image.load(path.join(img_dir, filename)).convert()
    img.set_colorkey(BLACK)
    explosion_anim['player'].append(img)
powerup_images = {}
powerup_images['shield'] = pygame.image.load(path.join(img_dir, 'shield_gold.png')).convert()
powerup_images['gun'] = pygame.image.load(path.join(img_dir, 'bolt_gold.png')).convert()


# Load all game sounds
shoot_sound = pygame.mixer.Sound(path.join(snd_dir, 'pew.wav'))
shield_sound = pygame.mixer.Sound(path.join(snd_dir, 'pow4.wav'))
power_sound = pygame.mixer.Sound(path.join(snd_dir, 'pow5.wav'))
expl_sounds = []
for snd in ['expl3.wav', 'expl6.wav']:
    expl_sounds.append(pygame.mixer.Sound(path.join(snd_dir, snd)))
player_die_sound = pygame.mixer.Sound(path.join(snd_dir, 'rumble1.ogg'))
pygame.mixer.music.load(path.join(snd_dir, 'tgfcoder-FrozenJam-SeamlessLoop.ogg'))
pygame.mixer.music.set_volume(0.4)

pygame.mixer.music.play(loops=-1)
# Game loop
game_over = True
running = True
while running:
    if game_over:
        show_go_screen()
        game_over = False
        all_sprites = pygame.sprite.Group()
        mobs = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        powerups = pygame.sprite.Group()
        player = Player()
        all_sprites.add(player)
        for i in range(8):
            newmob(player)
        score = 0

    # keep loop running at the right speed
    clock.tick(FPS)
    # Process input (events)
    for event in pygame.event.get():
        # check for closing window
        if event.type == pygame.QUIT:
            running = False

    # Update
    all_sprites.update()

    # check to see if a bullet hit a mob
    hits = pygame.sprite.groupcollide(mobs, bullets, False, True)
    for mob, bullet_list in hits.items():
        # Increment continuous hits for this mob
        mob.continuous_hits += len(bullet_list)
        score += 50 - mob.radius
        random.choice(expl_sounds).play()
        expl = Explosion(mob.rect.center, 'lg')
        all_sprites.add(expl)
        if random.random() > 0.9:
            pow = Pow(mob.rect.center)
            all_sprites.add(pow)
            powerups.add(pow)
        # Remove the mob after handling hit
        mob.kill()
        newmob(player)

    # check to see if a mob hit the player
    hits = pygame.sprite.spritecollide(player, mobs, True, pygame.sprite.collide_circle)
    for hit in hits:
        player.shield -= hit.radius * 2
        expl = Explosion(hit.rect.center, 'sm')
        all_sprites.add(expl)
        newmob(player)
        if player.shield <= 0:
            player_die_sound.play()
            death_explosion = Explosion(player.rect.center, 'player')
            all_sprites.add(death_explosion)
            player.hide()
            player.lives -= 1
            player.shield = 100

    # check to see if player hit a powerup
    hits = pygame.sprite.spritecollide(player, powerups, True)
    for hit in hits:
        if hit.type == 'shield':
            player.shield += random.randrange(10, 30)
            shield_sound.play()
            if player.shield >= 100:
                player.shield = 100
        if hit.type == 'gun':
            player.powerup()
            power_sound.play()

    # if the player died and the explosion has finished playing
    if player.lives == 0 and not death_explosion.alive():
        game_over = True

    # Draw / render
    screen.fill(BLACK)
    screen.blit(background, background_rect)
    all_sprites.draw(screen)
    draw_text(screen, str(score), 18, WIDTH / 2, 10)
    draw_shield_bar(screen, 5, 5, player.shield)
    draw_lives(screen, WIDTH - 100, 5, player.lives, player_mini_img)
    
    # Draw skill panel if open
    if player.skill_panel_open:
        # Draw panel background
        panel_rect = pygame.Rect(100, 100, WIDTH - 200, HEIGHT - 200)
        pygame.draw.rect(screen, (50, 50, 50), panel_rect)
        pygame.draw.rect(screen, WHITE, panel_rect, 2)
        
        # Draw skill options
        draw_text(screen, "Skill Panel (Press 1/2/3 to select)", 24, WIDTH / 2, 130)
        draw_text(screen, "1. Dash - Short teleport (5s cooldown)", 18, WIDTH / 2, 200)
        draw_text(screen, "2. Freeze - Slow enemies (3s duration, 10s cooldown)", 18, WIDTH / 2, 250)
        draw_text(screen, "3. Shield - Invincibility (3s duration, 8s cooldown)", 18, WIDTH / 2, 300)
        draw_text(screen, "Press Q to close", 18, WIDTH / 2, 380)
        
    # Draw skill cooldowns
    draw_text(screen, "Skills Cooldown:", 18, 10, 40)
    now = pygame.time.get_ticks()
    
    # Dash cooldown
    dash_cooldown = player.skills['dash']['cooldown'] - (now - player.skills['dash']['last_used'])
    if dash_cooldown > 0:
        draw_text(screen, f"Dash: {dash_cooldown // 1000}s", 16, 10, 60)
    else:
        draw_text(screen, "Dash: Ready", 16, 10, 60)
    
    # Freeze cooldown
    freeze_cooldown = player.skills['freeze']['cooldown'] - (now - player.skills['freeze']['last_used'])
    if freeze_cooldown > 0:
        draw_text(screen, f"Freeze: {freeze_cooldown // 1000}s", 16, 10, 80)
    else:
        draw_text(screen, "Freeze: Ready", 16, 10, 80)
    
    # Shield cooldown
    shield_cooldown = player.skills['shield']['cooldown'] - (now - player.skills['shield']['last_used'])
    if shield_cooldown > 0:
        draw_text(screen, f"Shield: {shield_cooldown // 1000}s", 16, 10, 100)
    else:
        draw_text(screen, "Shield: Ready", 16, 10, 100)
        
    # Draw active skill indicator
    for skill_name, skill in player.skills.items():
        if skill['active']:
            remaining_time = player.skill_duration - (now - player.skill_active_time)
            if skill_name == 'freeze':
                draw_text(screen, f"Freeze Active: {remaining_time // 1000}s", 18, WIDTH - 150, 40)
            elif skill_name == 'shield':
                draw_text(screen, f"Shield Active: {remaining_time // 1000}s", 18, WIDTH - 150, 40)
    
    # *after* drawing everything, flip the display
    pygame.display.flip()

pygame.quit()
