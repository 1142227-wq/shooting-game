from pygame import *
from random import randint

# load functions for working with fonts separately
font.init()
game_font = font.Font(None, 36)

#background music
mixer.init()
mixer.music.load('back_music.ogg')
mixer.music.set_volume(1)
mixer.music.play()

destroy_effect = mixer.Sound('destroy_sound.ogg')

# Create the window
win_width = 700
win_height = 500
display.set_caption("Shooter")
window = display.set_mode((win_width, win_height))

#Variable pictures:
img_back1 = transform.scale(image.load('map1.png'), (win_width, win_height + 50))
img_pistol = transform.scale(image.load("gun1.png"), (50, 70))
img_bazooka = transform.scale(image.load("gun2.png"), (50, 70))
img_minigun = transform.scale(image.load("gun3.png"), (50, 70))
img_bullet = transform.scale(image.load("bullet.png"), (15, 20))
img_zombie1 = transform.scale(image.load("zombie1.png"), (50, 50))
img_zombie2 = transform.scale(image.load("zombie2.png"), (50, 50))
img_zombie3 = transform.scale(image.load("zombie3.png"), (50, 50))


score = 0
goal = 10
lost = 0
base_health = 10
clock = time.Clock()
FPS = 60


# Enemy spawn settings
spawn_counter = 0
spawn_delay = randint(30, 60)
MAX_ENEMIES = 6

# Zombie progression system
zombie_level = 1  # Current zombie level (1, 2, or 3)
zombies_killed = 0  # Track total zombies killed
ZOMBIES_PER_LEVEL = 10  # Zombies needed to advance to next level


class HealthBar:
    def __init__(self, x, y, width, height, max_health):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.max_health = max_health
        self.current_health = max_health
        self.background_color = (128, 128, 128)  # Gray
        self.health_color = (255, 0, 0)  # Red

    def draw(self, surface):
        # Draw background (gray)
        draw.rect(surface, self.background_color,
                  (self.x, self.y, self.width, self.height))

        # Draw current health (red)
        current_health_width = int((self.current_health / self.max_health) * self.width)

        draw.rect(surface, self.health_color,
                  (self.x, self.y, current_health_width, self.height))

    def decrease_health(self, amount=1):
        self.current_health = max(0, self.current_health - amount)
        return self.current_health <= 0

    def reset(self):
        self.current_health = self.max_health


class GameSprite(sprite.Sprite):# parent class
    def __init__(self, player_image, player_x, player_y, sice_x, sice_y, player_speed):
        sprite.Sprite.__init__(self)# inherit all methods from the parent class
        self.image = player_image
        self.speed = player_speed
        self.rect = self.image.get_rect()#create rectangle around the sprite
        self.rect.x = player_x
        self.rect.y = player_y

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))


class Player(GameSprite):
    def __init__(self, player_image, player_x, player_y, sice_x, sice_y, player_speed):
        GameSprite.__init__(self, player_image, player_x, player_y, sice_x, sice_y, player_speed)

        self.shift_x = 8
        self.shift_y = -5
        self.bullet_speed = -10
        self.reload_time = 30# 0.5s
        self.reload_counter = 0
        self.current_weapon = "pistol"
        self.weapon_demage = 1

    def update(self):
        keys = key.get_pressed()# which key are pressed

        if keys[K_a] and self.rect.x > 5:
            self.rect.x -= self.speed

        if keys[K_d] and self.rect.x < win_width - 50:
            self.rect.x += self.speed

        if keys[K_w] and self.rect.y > 75:
            self.rect.y -= self.speed

        if keys[K_s] and self.rect.y < win_height - 70:
            self.rect.y += self.speed

        if keys[K_1]:
            self.image = img_pistol#Update image
            self.shift_x = 8
            self.shift_y = -5
            self.bullet_speed = -10
            self.reload_time = 30# 0.5s
            self.current_weapon = "pistol"
            self.weapon_demage = 1#pistol demage

        if keys[K_2]:
            self.image = img_bazooka#Update image
            self.shift_x = -22
            self.shift_y = -15
            self.bullet_speed = -8
            self.reload_time = 60# 1s
            self.current_weapon = "bazooka"
            self.weapon_demage = 3#bazooka demage

        if keys[K_3]:
            self.image = img_minigun#Update image
            self.shift_x = -13
            self.shift_y = -11
            self.bullet_speed = -12
            self.reload_time = 15# 0.25s
            self.current_weapon = "minigun"
            self.weapon_demage = 2#minigun demage

        if self.reload_counter > 0:
            self.reload_counter -= 1

    def fire(self):
        if self.reload_counter == 0:#Only fine if reload
            bullet = Bullet(img_bullet, self.rect.centerx + self.shift_x,
                            self.rect.top + self.shift_y, 15, 20, self.bullet_speed)

            bullet.damage = self.weapon_demage
            bullets.add(bullet)

            self.reload_counter = self.reload_time#Start reload


class Enemy(GameSprite):
    def __init__(self, player_image, player_x, player_y, sice_x, sice_y, player_speed, zombie_type=1):
        super().__init__(player_image, player_x, player_y, sice_x, sice_y, player_speed)

        self.zombie_type = zombie_type
        self.health = zombie_type

    def update(self):
        self.rect.y += self.speed

        if self.rect.y > win_height:#when they go over the screen, respawn
            self.rect.x = randint(40, win_width - 50)
            self.rect.y = 0 #take the enemy back to the top

    def take_damage(self, damage=1):
        self.health -= damage
        return self.health <= 0 # check the negative


class Bullet(GameSprite):
    def update(self):
        self.rect.y += self.speed

        if self.rect.y < 0:
            self.kill()


player = Player(img_pistol, 250, 400, 50, 70, 8)
health_bar = HealthBar(100, 475, 500, 20, base_health)

monsters = sprite.Group()
bullets = sprite.Group()

finish = False
run = True

def draw_gui():
    score_text = game_font.render("score:" + str(score), True, (255, 255, 255))
    window.blit(score_text, (win_width - 100, 10))

    weapon_text = game_font.render("Weapon: " + player.current_weapon, True, (255, 255, 255))
    window.blit(weapon_text, (10, 10))

    level_text = game_font.render("Level:" + str(zombie_level), True, (255, 255, 255))
    window.blit(level_text, (10, 50))

while run:
    for e in event.get():
        if e.type == QUIT:
            run = False

        elif e.type == KEYDOWN:
            if e.key == K_SPACE and not finish:
                player.fire()

    if not finish:
        window.blit(img_back1, (0, 0))
        player.update()
        player.reset()
        health_bar.draw(window)
        bullets.draw(window)
        bullets.update()

        spawn_counter += 1

        #LEVEL up
        if zombies_killed >= ZOMBIES_PER_LEVEL and zombie_level < 3:
            zombie_level += 1
            zombies_killed -= ZOMBIES_PER_LEVEL

        if spawn_counter >= spawn_delay and len(monsters) < MAX_ENEMIES:

            if zombie_level == 1:
                zombie_type = 1
                zombie_img = img_zombie1

            elif zombie_level == 2:
                if randint(1, 10) <= 7:#set 70% for lv2
                    zombie_type = 2
                    zombie_img = img_zombie2
                else:
                    zombie_type = 1
                    zombie_img = img_zombie1

            else:
                rand = randint(1, 10)

                if rand <= 5:
                    zombie_type = 3
                    zombie_img = img_zombie3

                elif rand <= 8:
                    zombie_type = 2
                    zombie_img = img_zombie2

                else:
                    zombie_type = 1
                    zombie_img = img_zombie1

            monster = Enemy(zombie_img, randint(40, win_width - 50),
                            -30, 50, 50, randint(1, 2), zombie_type)

            monsters.add(monster)
            spawn_counter = 0
            spawn_delay = randint(30, 60)#the time to wait to spawn next monster

        monsters.draw(window)
        monsters.update()

        for monster in monsters:
            if monster.rect.bottom >= win_height - 40:# if the monster go the screen

                monsters.remove(monster)

                if health_bar.decrease_health():#check if the user die
                    finish = True#stop the game
                    break

        #check the collision between bullets and monsters
        if not finish:
            for bullet in bullets:
                for monster in monsters:
                    if sprite.collide_rect(bullet, monster):
                        bullets.remove(bullet)# made the bullet disappear

                        if monster.take_damage(bullet.damage):#if the zombie die
                            destroy_effect.play()
                            monsters.remove(monster)
                            score += monster.zombie_type
                            zombies_killed += 1

                        break

        if not finish:
            for monster in monsters:
                if sprite.collide_rect(player, monster):
                    player.rect.x = 350
                    player.rect.y = 400#respawn player

                    monsters.remove(monster)# reset monster

                    if health_bar.decrease_health():# if the player health = 0
                        finish = True #stop the game
                        break

        health_bar.draw(window)
        draw_gui()

    if finish:#WHEN LOSE
        window.fill((0, 0, 0)) #black background
        
        # Draw "YOU LOSE" text
        lose_text = game_font.render("YOU LOSE", True, (255, 0, 0))  # Red color
        lose_rect = lose_text.get_rect()
        lose_rect.center = (win_width // 2, win_height // 2 - 50)
        window.blit(lose_text, lose_rect)
        
        # Draw final score
        final_score_text = game_font.render("Final Score: " + str(score), True, (255, 255, 255))
        final_score_rect = final_score_text.get_rect()
        final_score_rect.center = (win_width // 2, win_height // 2 + 50)
        window.blit(final_score_text, final_score_rect)
    display.update()
    clock.tick(FPS)

quit()
