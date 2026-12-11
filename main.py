#import modules and files
import pygame
import random
import math
import time
from sys import exit
from spritesheet import SpriteSheet

#initialize pygame modules
pygame.init()

#set variables
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
PLAYER_FACTOR = 5
screen_x = 0
screen_y = 0
level_bounds = [[-1, 9, -1, 9], [0, 30, 0, 0]]
font = pygame.font.Font("Ubuntu-Bold.ttf", 200)

#controller things
WITH_CONTROLLER = pygame.joystick.get_count() >= 1

#window stuff
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Kenneth Ronald Blue")

#load images
bg = pygame.image.load("City Background.png").convert()
bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
platform_img = pygame.image.load("Platform.png").convert_alpha()
player_sheet = pygame.image.load("Kenneth Ronald Blue.png").convert_alpha()
player_sheet = SpriteSheet(player_sheet, 3, 1)
star_sheet = pygame.image.load("Rotating Star.png").convert_alpha()
star_sheet = SpriteSheet(star_sheet, 6, 1)
portal_sheet = pygame.image.load("Portal.png").convert_alpha()
portal_sheet = SpriteSheet(portal_sheet, 2, 1)
wave_sheet = pygame.image.load("Wave.png").convert_alpha()
wave_sheet = SpriteSheet(wave_sheet, 3, 1)
rock_img = pygame.transform.scale_by(pygame.image.load("Rock.png").convert_alpha(), 4)
rock_sheet = pygame.image.load("Rock guy.png").convert_alpha()
rock_sheet = SpriteSheet(rock_sheet, 4, 1)
fire_sheet = pygame.image.load("Fiery meteor thing.png").convert_alpha()
fire_sheet = SpriteSheet(fire_sheet, 4, 1)
mine_sheet = pygame.image.load("Breaking rock.png").convert_alpha()
mine_sheet = SpriteSheet(mine_sheet, 5, 1)
disney_sheet = SpriteSheet(pygame.image.load("Castle of Disney.png").convert(), 10, 1)
pygame.display.set_icon(player_sheet.get_frame(0, 0))

#define classes
#SpriteSheet was defined in spritesheet.py for use in other games because it's cool

#this class is for anything that is shown in the game
class GameThing(pygame.sprite.Sprite):
    #takes an x and y position to position on screen and then width and height for rect
    def __init__(self, x, y, img, factor, spritesheet = False):
        super().__init__()
        self.x = x
        self.y = y
        self.img = img
        self.factor = factor
        self.spritesheet = spritesheet
        if spritesheet:
            self.img_speed = spritesheet[1]
            self.spritesheet = spritesheet[0]
        self.mask = pygame.mask.from_surface(pygame.transform.scale_by(self.img, self.factor))
        self.rect = pygame.Rect(x-screen_x, y-screen_y, self.img.get_width()*factor, self.img.get_height()*factor)
    #to position the rect relative to the screen
    def position(self):
        self.rect.x = self.x - screen_x
        self.rect.y = self.y - screen_y
    #to draw the GameThing on screen
    def draw(self):
        self.position()
        self.update_img()
        surface = pygame.transform.scale_by(self.img, self.factor)
        screen.blit(surface, (self.rect.x, self.rect.y))
    def update_img(self):
        if self.spritesheet:
            self.img = self.spritesheet.get_frame((pygame.time.get_ticks()//self.img_speed)%self.spritesheet.rows, 0)
#this class is for the player
class Player(GameThing):
    #takes a width and height because the x and y change over time
    def __init__(self, factor):
        super().__init__(-1*SCREEN_WIDTH/2, -1*SCREEN_HEIGHT/2, player_sheet.get_frame((pygame.time.get_ticks()//60)%3, 0), factor, spritesheet=[player_sheet, 5])
        self.xvel = 1
        self.dir = 0
        self.speed = (-1*self.dir+90)/4
    #draw from the spritesheet
    def draw(self):
        self.update_img()
        self.img = pygame.transform.rotate(self.img, -1*self.dir)
        if self.xvel >= 0:
            self.img = pygame.transform.flip(self.img, True, False)
        self.position()
        surface = pygame.transform.scale_by(self.img, self.factor)
        screen.blit(surface, (self.rect.x, self.rect.y))
    #move player using its direction and a distance; trigonomotry!
    def move(self, dist):
        self.x += self.xvel*dist*math.cos(math.radians(self.dir))
        self.y -= dist*math.sin(math.radians(self.dir))
    #update the player's .img for the current tick
    def update_img(self):
        self.img = player_sheet.get_frame((pygame.time.get_ticks()//(math.exp(-0.5*self.speed)))%3, 0)
    #reset the player's position and values
    def kill(self):
        self.x, self.y = level_bounds[level_num][0] + SCREEN_WIDTH/2, level_bounds[level_num][2] + SCREEN_HEIGHT/2
        self.dir = 0
        self.xvel = 1
        fade(True, 0.2)
#this class is the platforms
class Platform(GameThing):
    #take an x and y, all platforms have the same size
    def __init__(self, x, y):
        super().__init__(x, y, platform_img, 8)

#this class is the stars
class Star(GameThing):
    #take an x and y, all stars have the same size
    def __init__(self, x, y):
        super().__init__(x, y, star_sheet.get_frame(0, 0), 3, spritesheet=[star_sheet, 60])

#counting things
class Counter:
    def __init__(self, img, font_name, font_color, x, y):
        self.img = img
        self.font = pygame.font.Font(font_name, self.img.get_height())
        self.x = x
        self.y = y
        self.color = font_color
        self.count = 0
    #draw the counter
    def draw(self):
        screen.blit(self.img, (self.x, self.y))
        text = self.font.render(f":{self.count}", False, self.color)
        screen.blit(text, (self.img.get_width() + self.x, self.img.get_height()/6 + self.y))
#the wave class
class Wave(GameThing):
    def __init__(self, up):
        super().__init__(screen_x + SCREEN_WIDTH, (not up)*SCREEN_HEIGHT + ((up-1) * wave_sheet.get_frame(0, 0).get_height() * 12), wave_sheet.get_frame(0, 0), 12, spritesheet=[wave_sheet, 150])
        self.up = up
    #move the wave left
    def move(self):
        self.x -= 5
        if self.x <= -SCREEN_WIDTH:
            self.kill()
    #draw the wave
    def draw(self):
        self.position()
        self.update_img()
        surface = pygame.transform.scale_by(self.img, self.factor)
        if self.up:
            surface = pygame.transform.flip(surface, False, True)
        screen.blit(surface, (self.rect.x, self.rect.y))
#the rock class
class Rock(GameThing):
    #the bg is True when the rock is in the background being thrown by the rock guy
    def __init__(self, x, bg=False):
        self.bg = bg
        super().__init__(x*(not self.bg), (-SCREEN_HEIGHT)*(not self.bg) + (SCREEN_HEIGHT - rock_sheet.image.get_height()/4 * 4)*self.bg, rock_img, 3 - 2*self.bg)
    #moves the rock down
    def move(self):
        self.y += 10*(not self.bg) + -5*(self.bg)
        if (self.y > SCREEN_HEIGHT and not self.bg) or (self.y < -SCREEN_HEIGHT and self.bg):
            self.kill()
    #puts the rock rect in the correct spot on screen
    def position(self):
        if not self.bg:
            super().position()
        else:
            self.rect.x = 7*SCREEN_WIDTH - 0.5 * screen_x + (rock_sheet.image.get_width()*6 - self.rect.width)/2
            self.rect.y = self.y
#the meteor class
class Meteor(GameThing):
    def __init__(self, x):
        super().__init__(x, -SCREEN_HEIGHT, fire_sheet.get_frame(0, 0), 4, spritesheet=[fire_sheet, 60])
    #moves down and a bit to the left
    def move(self):
        self.x -= 3
        self.y += 10
        if self.y > SCREEN_HEIGHT*2:
            self.kill()
#a class for the rock that is broken
class BreakRock:
    def __init__(self, broken=0, img=mine_sheet.get_frame(0, 0)):
        self.broken = broken
        self.img = img
    #can be mined
    def mine(self):
        self.broken += 1
    #to draw the rock on screen
    def draw(self):
        self.img = mine_sheet.get_frame(self.broken, 0)
        self.img = pygame.transform.scale(self.img, (min(SCREEN_HEIGHT, SCREEN_WIDTH), min(SCREEN_HEIGHT, SCREEN_WIDTH)))
        screen.blit(self.img, ((SCREEN_WIDTH-SCREEN_HEIGHT)/2 * (SCREEN_WIDTH>SCREEN_HEIGHT), (SCREEN_HEIGHT-SCREEN_WIDTH)/2 * (SCREEN_HEIGHT>SCREEN_WIDTH)))
#a class for the Disney castle
class Castle:
    def __init__(self):
        self.img = disney_sheet.get_frame(0, 0)
        self.topleft = ((SCREEN_WIDTH-SCREEN_HEIGHT)/2 * (SCREEN_WIDTH>SCREEN_HEIGHT), (SCREEN_HEIGHT-SCREEN_WIDTH)/2 * (SCREEN_HEIGHT>SCREEN_WIDTH))
        self.POINTS = [(-SCREEN_WIDTH, -SCREEN_WIDTH, 0), (0.1, 0.5, 45), (0.2, 0.35, 30), (0.3, 0.28, 20), (0.44, 0.25, 10), (0.6, 0.275, 0), (0.7, 0.34, -10), (0.79, 0.43, -20), (0.82, 0.55, -60), (0.85, 0.65, -80)]
    #draw using frame number
    def draw(self, frame):
        screen.fill((48, 68, 212))
        self.img = disney_sheet.get_frame(frame, 0)
        self.img = pygame.transform.scale(self.img, (min(SCREEN_HEIGHT, SCREEN_WIDTH), min(SCREEN_HEIGHT, SCREEN_WIDTH)))
        screen.blit(self.img, self.topleft)
    #do the animation
    def fly(self):
        player_img = player_sheet.get_frame(0, 0)
        player_img = pygame.transform.scale_by(player_img, 4)
        player_img = pygame.transform.flip(player_img, True, False)
        for i in range(10):
            self.draw(i)
            screen.blit(pygame.transform.rotate(player_img, self.POINTS[i][2]), (self.topleft[0] + self.POINTS[i][0]*self.img.get_width(), self.topleft[1] + self.POINTS[i][1]*self.img.get_height()))
            pygame.display.flip()
            time.sleep(0.15)
#define functions
#this function controls the screen and draws the background
def background_stuff():
    global screen_x
    global screen_y
    screen_x = player.x-(SCREEN_WIDTH-16*player.factor)//2
    screen_y = player.y-(SCREEN_HEIGHT-16*player.factor)//2
    if screen_x <= level_bounds[level_num][0]*SCREEN_WIDTH:
        screen_x = level_bounds[level_num][0]*SCREEN_WIDTH
    if screen_x >= level_bounds[level_num][1]*SCREEN_WIDTH:
        screen_x = level_bounds[level_num][1]*SCREEN_WIDTH
    if screen_y <= level_bounds[level_num][2]*SCREEN_HEIGHT:
        screen_y = level_bounds[level_num][2]*SCREEN_HEIGHT
    if screen_y >= level_bounds[level_num][3]*SCREEN_HEIGHT:
        screen_y = level_bounds[level_num][3]*SCREEN_HEIGHT
    screen.fill((255, 255, 255))
    screen.blit(bg, ((-0.5*screen_x)%SCREEN_WIDTH-SCREEN_WIDTH, (-0.5*screen_y)%SCREEN_HEIGHT-SCREEN_HEIGHT))
    screen.blit(bg, ((-0.5*screen_x)%SCREEN_WIDTH-SCREEN_WIDTH, (-0.5*screen_y)%SCREEN_HEIGHT))
    screen.blit(bg, ((-0.5*screen_x)%SCREEN_WIDTH, (-0.5*screen_y)%SCREEN_HEIGHT-SCREEN_HEIGHT))
    screen.blit(bg, ((-0.5*screen_x)%SCREEN_WIDTH, (-0.5*screen_y)%SCREEN_HEIGHT))
    if level_num == 1:
        rock_frame = rock_sheet.get_frame((pygame.time.get_ticks()//300 + 2)%4, 0)
        screen.blit(pygame.transform.scale_by(rock_frame, 6), (7*SCREEN_WIDTH - 0.5 * screen_x, SCREEN_HEIGHT - rock_frame.get_height() * 6))
        if (pygame.time.get_ticks()//150)%4 == 0:
            if bg_rocks:
                if max((rock.y for rock in bg_rocks)) < rock_frame.get_height() * 6:
                    bg_rocks.add(Rock(0, True))
            else:
                    bg_rocks.add(Rock(0, True))
        for rock in bg_rocks:
            rock.move()
            rock.draw()
#a function for fading in/out
def fade(out, length):
    fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    fade_in = 255*(not out)
    fade.set_alpha(fade_in)
    screen_backup = screen.copy()
    for i in range(25):
        screen.blit(screen_backup, (0, 0))
        fade_in += 10.2*(out-0.5)*2
        fade.set_alpha(fade_in)
        screen.blit(fade, (0, 0))
        pygame.display.flip()
        time.sleep(length/25)
    screen.blit(screen_backup, (0, 0))
#a function to fade out but it is a weird animation
def ruin(screen, length):
    ruin_bg = screen.copy()
    backup_screen = screen.copy()
    for i in range(25):
        ruin_bg = pygame.transform.scale(ruin_bg, (SCREEN_WIDTH*(1-i/50), SCREEN_HEIGHT*(1-i/50)))
        ruin_bg = pygame.transform.rotate(ruin_bg, 3*i)
        ruin_bg = pygame.transform.scale(ruin_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        ruin_bg = pygame.transform.rotate(ruin_bg, -3*i)
        screen.blit(ruin_bg, (0, 0))
        pygame.display.update()
        time.sleep(length/25)
#this function gets the buttons of the controller or keyboard that are pressed
def get_pressed(cont):
    global right_pressed, left_pressed, up_pressed, down_pressed, start_pressed, select_pressed, a_pressed, b_pressed
    if cont:
        right_pressed = controller.get_axis(0) >= 0.5
        left_pressed = controller.get_axis(0) <= -0.5
        up_pressed = controller.get_axis(1) <= -0.5
        down_pressed = controller.get_axis(1) >= 0.5
        #I commented these because I won't use them but I wanted to know what each button was.
        #start_pressed = controller.get_button(9)
        #select_pressed = controller.get_button(8)
        #a_pressed = controller.get_button(1)
        #b_pressed = controller.get_button(2)
    else:
        right_pressed = pygame.key.get_pressed()[pygame.K_RIGHT]
        left_pressed = pygame.key.get_pressed()[pygame.K_LEFT]
        up_pressed = pygame.key.get_pressed()[pygame.K_UP]
        down_pressed = pygame.key.get_pressed()[pygame.K_DOWN]
#this moves the player
def move_player(player):
    #some fun exponential stuff
    if right_pressed:
        player.xvel += -0.2*(player.xvel-1)
    if left_pressed:
        player.xvel += -0.2*(player.xvel+1)
    if up_pressed:
        player.dir += -0.05*(player.dir-70)
    if down_pressed:
        player.dir += -0.05*(player.dir+90)
    if (not down_pressed) and (not up_pressed) and (not player.on_plat):
        player.dir += -0.05*(player.dir+10)
    player.speed = (-1*player.dir+90)/4
    player.move(player.speed)

    #make sure the player doesn't leave the bounds
    if player.y >= (level_bounds[level_num][3]+2)*SCREEN_HEIGHT - player.rect.height:
        player.kill()
    if player.x <= level_bounds[level_num][0]*SCREEN_WIDTH:
        player.x = level_bounds[level_num][0]*SCREEN_WIDTH
    if player.x + player.rect.width >= (level_bounds[level_num][1]+1)*SCREEN_WIDTH:
        player.x = (level_bounds[level_num][1]+1)*SCREEN_WIDTH - player.rect.width
    if player.y <= level_bounds[level_num][2]*SCREEN_HEIGHT:
        player.y = level_bounds[level_num][2]*SCREEN_HEIGHT

#create class instances (objects)
player = Player(PLAYER_FACTOR)
starnum = Counter(pygame.transform.scale_by(star_sheet.get_frame(0, 0), 5), None, (255, 255, 255), 0, 0)
if WITH_CONTROLLER:
    controller = pygame.joystick.Joystick(0)
platforms = pygame.sprite.Group()
for i in range(100):
    platforms.add(Platform((-1*SCREEN_WIDTH*i)%(10*SCREEN_WIDTH)+random.randint(-100, 100), (SCREEN_HEIGHT*i)//(10)+random.randint(-100, 100)))
stars = pygame.sprite.Group()
star_plats = random.sample(range(len(platforms)), 25)
if not 0 in star_plats:
    star_plats.append(0)
for i in range(len(platforms)):
    if i in star_plats:
        stars.add(Star((platforms.sprites()[i].x+(platforms.sprites()[i].rect.width-48)/2), (platforms.sprites()[i].y-64)))

#game loop things
running = True
player.on_plat = False
level_num = 0
clock = pygame.time.Clock()

#game loop for level 1
while running:
    #if the window's X clicked then stop loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            level_num = -1

    #set which keys are pressed
    get_pressed(WITH_CONTROLLER)
    
    #move the player
    move_player(player)

    #collision
    for plat in platforms:
        plat.position()
    player.position()
    plat_touches = pygame.sprite.spritecollide(player, platforms, False) #gets collided platforms
    #a bunch of math to see where the player hit the platform and do thigs respectively.
    if plat_touches:
        hit_plat = plat_touches[0]
        collision_bounds = (player.speed+1)
        if (player.rect.right <= hit_plat.rect.left + collision_bounds or player.rect.left >= hit_plat.rect.right - collision_bounds) and player.rect.bottom >= hit_plat.rect.top + collision_bounds:
            player.xvel *= -1
            if player.rect.right <= hit_plat.rect.left + collision_bounds:
                player.x = hit_plat.x - player.rect.width
            else:
                player.x = hit_plat.x + hit_plat.rect.width
        elif player.rect.top >= hit_plat.rect.bottom - collision_bounds:
            player.dir *= -1
        elif player.rect.bottom <= hit_plat.rect.top + collision_bounds:
            player.on_plat = True
            player.y = hit_plat.y - player.rect.height
            if player.dir >= -45:
                player.dir = 0
                player.y += 5 * (not up_pressed)
            else:
                player.dir *= -1
        else:
            player.xvel *= -1
    else:
        player.on_plat = False
    star_touches = pygame.sprite.spritecollide(player, stars, True) #get the stars collided with
    for star in star_touches:
        starnum.count += 1 #add a point for every star collected

    if starnum.count >= 15: #when the player gets 15 stars, create a portal
        try:
            portal
            if player.rect.colliderect(portal.rect):
                running = False #if the portal is touched go to the next level
        except NameError: #if there is no portal make one
            portal = GameThing(player.x + (800*abs(player.xvel)/player.xvel), player.y, portal_sheet.get_frame(0, 0), 5, spritesheet=[portal_sheet, 100])

    #drawing things
    background_stuff()
    player.draw()
    try:
        portal
        portal.draw()
    except NameError:
        pass
    for platform in platforms:
        platform.draw()
    for star in stars:
        star.draw()
    starnum.draw()
    pygame.display.flip()

    #wait until 60 fps is met
    clock.tick(60)

#close the window and stop if exited
if level_num < 0:
    pygame.quit()
    exit(0)

#fade into black
fade(True, 1)
level_num += 1

#remove all previous sprites
stars.empty()
platforms.empty()

#change background
bg = pygame.image.load("Mountainous sky.png").convert()
bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))

#new sprite groups
waves = pygame.sprite.Group()
rocks = pygame.sprite.Group()
bg_rocks = pygame.sprite.Group()
meteors = pygame.sprite.Group()

#starting variables and visuals
background_stuff()
player.x = -1*SCREEN_WIDTH
player.y = 0
player.xvel = 1
player.draw()
pygame.display.flip()
fade(False, 1)

#level 2
running = True
elapsed_sec = 0
while running:
    #if the window's X clicked then stop loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            level_num = -1
    
    #get pressed buttons
    get_pressed(WITH_CONTROLLER)

    #move player
    move_player(player)

    #spawn waves, rocks, and meteors
    if player.x < 10*SCREEN_WIDTH:
        if max(((wave.x * (wave.x < (screen_x + 2*SCREEN_WIDTH))) for wave in waves), default = 0) < screen_x + SCREEN_WIDTH/3:
            waves.add(Wave(random.randint(0, 1)))
        if not waves:
            waves.add(Wave(random.randint(0, 1)))
    if player.x < 20*SCREEN_WIDTH and player.x > 9*SCREEN_WIDTH:
        elapsed_sec += dt/1000
        if elapsed_sec >= 1:
            elapsed_sec -= 1
            rocks.add(Rock(random.randint(int(screen_x + 1.5 *SCREEN_WIDTH), int(screen_x + 2.5 * SCREEN_WIDTH))))
        if not rocks:
            rocks.add(Rock(random.randint(int(screen_x + 1.5 *SCREEN_WIDTH), int(screen_x + 2.5 * SCREEN_WIDTH))))
    if player.x < 29*SCREEN_WIDTH and player.x > 20*SCREEN_WIDTH:
        elapsed_sec += dt/1000
        if elapsed_sec >= 0.5:
            elapsed_sec -= 0.5
            meteors.add(Meteor(random.randint(int(screen_x+SCREEN_WIDTH/2), int(screen_x+3*SCREEN_WIDTH))))

    #move waves, rocks, and meteors
    for wave in waves: wave.move()
    for rock in rocks: rock.move()
    for meteor in meteors: meteor.move()

    #check for collision between the player and waves, rocks, and meteors using sprite masks for better collision than rectangles because waves and meteors have lots of empty space.
    player.position()
    for wave in waves: wave.position()
    for rock in rocks: rock.position()
    for meteor in meteors: meteor.position()
    if pygame.sprite.spritecollide(player, waves, False):
        if pygame.sprite.spritecollide(player, waves, False, pygame.sprite.collide_mask): player.kill()
    if pygame.sprite.spritecollide(player, rocks, False):
        if pygame.sprite.spritecollide(player, rocks, False, pygame.sprite.collide_mask): player.kill()
    if pygame.sprite.spritecollide(player, meteors, False):
        if pygame.sprite.spritecollide(player, meteors, False, pygame.sprite.collide_mask): player.kill()

    #draw everything
    background_stuff()
    player.draw()
    for wave in waves: wave.draw()
    for rock in rocks: rock.draw()
    for meteor in meteors: meteor.draw()
    pygame.display.flip()

    #stop if player reaches the end
    if player.x >= 30.47*SCREEN_WIDTH:
        running = False
        level_num += 1

    #constant 60 fps
    dt = clock.tick(60)

#fade out and exit if X clicked
if level_num < 0:
    fade(True, 0.5)
    pygame.quit()
    exit(0)

#fade to black
fade(True, 2)

#delete sprites
meteors.empty()
rocks.empty()
waves.empty()
bg_rocks.empty()

#add new BreakRock and fill screen
rock = BreakRock()
screen.fill((43, 181, 80))
rock.draw()
fade(False, 0.75)

#level 3
pygame.event.clear()
running = True
while running:
    for event in pygame.event.get():
        #If X clicked leave
        if event.type == pygame.QUIT: 
            running = False
            level_num = -1
        #If button clicked mine rock
        elif event.type == pygame.JOYBUTTONDOWN or event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            if WITH_CONTROLLER and event.type == pygame.JOYBUTTONDOWN: #controller button
                if event.button == 2 or event.button == 1:
                    rock.mine()
                    if rock.broken >= 5:
                        running = False
                        level_num += 1
            elif event.type == pygame.MOUSEBUTTONDOWN: #mouse click
                rock.mine()
                if rock.broken >= 5:
                    running = False
                    level_num += 1
            else: #key press (space or down arrow)
                if event.key == pygame.K_SPACE or event.key == pygame.K_DOWN:
                    rock.mine()
                    if rock.broken >= 5:
                        running = False
                        level_num += 1
    #draw screen
    if running:
        screen.fill((43, 181, 80))
        rock.draw()
        pygame.display.flip()

#if X then fade out and exit
if level_num < 0:
    fade(True, 0.5)
    pygame.quit()
    exit(0)

#add Castle
castle = Castle()
ruin(screen, 1.5) #weird animation
fade(True, 0.5) #fade out to black
castle.draw(0) #add castle to screen
time.sleep(1) #wait on black screen
fade(False, 0.5) #fade into castle
time.sleep(1) #look at castle
castle.fly() #do castle arch animation
time.sleep(3) #3 second wait
fade(True, 1) #fade out to black
screen.fill((0, 0, 0)) #black baackground
win = font.render("You won!", False, (255, 255, 255)) #win text
player_img = pygame.transform.scale_by(player_sheet.get_frame(0, 0), 5) #Kenneth image
screen.blit(win, ((SCREEN_WIDTH-win.get_width())/2, (SCREEN_HEIGHT-win.get_height())/2)) #win text on screen
screen.blit(player_img, ((SCREEN_WIDTH+win.get_width()-1.8*player_img.get_width())/2, (SCREEN_HEIGHT+win.get_height()-2.3*player_img.get_height())/2)) #Kenneth as exclamation dot
fade(False, 0.5) #fade in
time.sleep(8) #8 second feeling of "I won."    
pygame.quit() #deinitialize pygame (closes window)
