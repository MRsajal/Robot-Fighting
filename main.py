import pygame
import sys
from collision_array import collision_array
import random

def run_game():

    pygame.init()

    SCREEN_WIDTH, SCREEN_HEIGHT = 800, 500

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Robot Fighting Game")
    running = True
    pygame.mixer.music.load("background.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)

    shoot_sound=pygame.mixer.Sound("shoot.mp3")
    shoot_sound.set_volume(0.2)

    map_img=pygame.image.load("map.png").convert()
    MAP_WIDTH, MAP_HEIGHT =  int(map_img.get_width()*1.5), int(map_img.get_height()*1.5)
    map_img = pygame.transform.scale(map_img, (MAP_WIDTH, MAP_HEIGHT))

    map_img1=pygame.image.load("untitled.png").convert_alpha()
    MAP_WIDTH1, MAP_HEIGHT1 =  int(map_img1.get_width()*1.5), int(map_img1.get_height()*1.5)
    map_img1 = pygame.transform.scale(map_img1, (MAP_WIDTH1, MAP_HEIGHT1))

    TILE_SIZE = 16

    TILES_X=MAP_WIDTH // TILE_SIZE
    TILES_Y=MAP_HEIGHT // TILE_SIZE


    class Player(pygame.sprite.Sprite):
        def __init__(self, x,y):
            super().__init__()
            self.player_width = 20
            self.player_height = 35

            def load_and_scale(path):
                img = pygame.image.load(path).convert_alpha()
                return pygame.transform.scale(img, (self.player_width, self.player_height))

            self.animations={
                "idle_right":[load_and_scale("Assault_Class/idle/right/0.png"),load_and_scale("Assault_Class/idle/right/1.png")],
                "idle_left":[load_and_scale("Assault_Class/idle/left/0.png"),load_and_scale("Assault_Class/idle/left/1.png")],
                "walk_right":[load_and_scale("Assault_Class/walk/right/0.png"),load_and_scale("Assault_Class/walk/right/1.png")],
                "walk_left":[load_and_scale("Assault_Class/walk/left/0.png"),load_and_scale("Assault_Class/walk/left/1.png")],
                "death_right":[load_and_scale(f"Assault_Class/death/right/{i}.png") for i in range(0,4)],
                "death_left":[load_and_scale(f"Assault_Class/death/left/{i}.png") for i in range(0,4)],
            }
            self.direction = "right"
            self.state = "idle"
            self.frame_index = 0
            self.image = self.animations["idle_right"][self.frame_index]
            self.rect = self.image.get_rect(center=(x, y))

            # Stats
            self.hp = 10
            self.max_hp = 10
            self.kill_count = 0
            self.damage = 10
            self.last_damage_time = 0
            self.coin=0

            # Animation timer
            self.animation_timer = 0

        def update(self,keys_pressed):
            if keys_pressed[pygame.K_LEFT]:
                self.direction="left"
                self.state="walk"
            elif keys_pressed[pygame.K_RIGHT]:
                self.direction="right"
                self.state="walk"
            elif keys_pressed[pygame.K_UP]:
                self.state="walk"
            elif keys_pressed[pygame.K_DOWN]:
                self.state="walk"
            else:
                self.state="idle"
            self.animate()


        def animate(self):
            self.animation_timer+=1
            if self.animation_timer>=10:
                self.animation_timer=0
                self.frame_index=(self.frame_index+1)%len(self.animations[f"{self.state}_{self.direction}"])
            self.image=self.animations[f"{self.state}_{self.direction}"][self.frame_index]

    class Enemy(pygame.sprite.Sprite):
        def __init__(self, x,y,images,hp=5,damage=1):
            super().__init__()
            self.images=images
            self.max_hp=hp
            self.hp=hp
            self.damage=damage
            self.state="idle"
            self.facing_right=True
            self.frame_index=0
            self.image=self.images["idle_right"][self.frame_index]
            self.rect=self.image.get_rect(topleft=(x,y))
            self.alive=True
            self.animation_timer=0
            self.death_animation_complete=False
            
        
        def update(self,player_rect,fireball_group,dt,map_x,map_y):
            if not self.alive:
                self.animate("death_"+("right" if self.facing_right else "left"),dt)
                if self.frame_index >= len(self.images["death_"+("right" if self.facing_right else "left")]) - 1:
                    self.death_animation_complete = True
                return
        
            for fireball in fireball_group:
                fireball_world_x = fireball.rect.x - map_x
                fireball_world_y = fireball.rect.y - map_y
                fireball_world_rect = pygame.Rect(fireball_world_x, fireball_world_y, fireball.rect.width, fireball.rect.height)
                
                if self.rect.colliderect(fireball_world_rect):
                    self.hp-=1
                    fireball.alive=False
                    if self.hp<=0:
                        self.alive=False
                        self.frame_index=0
                        self.animation_timer=0
                        break
            
            player_world_x = player_rect.centerx - map_x
            player_world_y = player_rect.centery - map_y
            
            dx,dy=0,0
            if player_world_x>self.rect.centerx:
                self.facing_right=True
                dx=1
            else:
                self.facing_right=False
                dx=-1

            if player_world_y>self.rect.centery:
                dy=1
            else:
                dy=-1

            if dx!=0 or dy!=0:
                self.rect.x+=dx
                self.rect.y+=dy
                self.animate("walk_"+("right" if self.facing_right else "left"),dt)
            else:
                self.animate("idle_"+("right" if self.facing_right else "left"),dt)
            
        def animate(self,action,dt):
            frames=self.images[action]
            self.animation_timer+=dt
            if self.animation_timer>=150:
                if not self.alive and self.frame_index >= len(frames) - 1:
                    return
                self.frame_index=(self.frame_index+1)%len(frames)
                self.animation_timer=0
            self.image=frames[self.frame_index]
        
        def respawn(self):
            self.alive = True
            self.hp = self.max_hp
            self.death_animation_complete = False
            self.frame_index = 0 
            self.animation_timer = 0
            self.state = "idle"
            self.rect.x = random.randint(200, 800)
            self.rect.y = random.randint(200, 600)

    class Gift(pygame.sprite.Sprite):
        def __init__(self, x,y,gift_type):
            super().__init__()
            self.type=gift_type
            if self.type=="heal":
                self.image=pygame.image.load("health.png").convert_alpha()
                self.image=pygame.transform.scale(self.image,(20,20))
            elif self.type=="coin":
                self.image=pygame.image.load("coin.png").convert_alpha()
                self.image=pygame.transform.scale(self.image,(20,20))
                
            self.rect=self.image.get_rect(center=(x,y))

    class Fireball(pygame.sprite.Sprite):
        def __init__(self, x,y,direction):
            super().__init__()
            self.images=[
                pygame.image.load("Fire/0.png").convert_alpha(),
                pygame.image.load("Fire/1.png").convert_alpha(),
                pygame.image.load("Fire/3.png").convert_alpha(),
            ]
            #self.images=[pygame.transform.scale(img,(20,20)) for img in self.images]
            if direction=="left":
                self.images=[pygame.transform.flip(img,True,False) for img in self.images]
            self.frame_index=0
            self.image=self.images[self.frame_index]
            self.rect=self.image.get_rect(center=(x,y))
            self.direction=direction
            self.animation_timer=0
            self.travel_distance=0
            self.max_distance=TILE_SIZE*6
            self.speed=6
            self.alive=True

        def update(self):
            if not self.alive:
                self.kill()
                return
                
            if self.direction=="right":
                self.rect.x+=self.speed
            else:
                self.rect.x-=self.speed
            self.travel_distance+=self.speed

            self.animation_timer+=1
            if self.animation_timer>=5:
                self.animation_timer=0
                self.frame_index=(self.frame_index+1)%len(self.images)
                self.image=self.images[self.frame_index]

            if self.travel_distance>=self.max_distance:
                self.kill()

    def can_move(new_map_x,new_map_y,player_rect,offset_x,offset_y):
        world_x=player_rect.centerx - (new_map_x)
        world_y=player_rect.centery - (new_map_y)

        effective_tile_size = int(TILE_SIZE * 2.3)

        tile_x=int(world_x // effective_tile_size)
        tile_y=int(world_y // effective_tile_size)
        if tile_x<0 or tile_x>=len(collision_array[0]) or tile_y<0 or tile_y>=len(collision_array):
            return False
        return collision_array[tile_y][tile_x]!=29

    def draw_collision_tiles(screen, map_x, map_y, offset_x, offset_y):
        effective_tile_size = int(TILE_SIZE * 2.3)
        for row_idx, row in enumerate(collision_array):
            for col_idx, tile_value in enumerate(row):
                if tile_value == 29:
                    # Calculate screen position of the tile
                    tile_screen_x = (col_idx * effective_tile_size) + (map_x)
                    tile_screen_y = (row_idx * effective_tile_size) + (map_y)

                    # Only draw if the tile is visible on screen
                    if (-effective_tile_size <= tile_screen_x <= SCREEN_WIDTH and 
                        -effective_tile_size <= tile_screen_y <= SCREEN_HEIGHT):
                        pygame.draw.rect(screen, (255, 0, 0), 
                                    (tile_screen_x, tile_screen_y, effective_tile_size, effective_tile_size))

    enemy_images={
        "idle_right":[pygame.image.load("Scarab/idle/right/0.png"),pygame.image.load("Scarab/idle/right/1.png")],
        "idle_left":[pygame.transform.flip(img,True,False) for img in [pygame.image.load("Scarab/idle/right/0.png"),pygame.image.load("Scarab/idle/right/1.png")]],
        "walk_right":[pygame.image.load("Scarab/walk/right/0.png"),pygame.image.load("Scarab/walk/right/1.png"),pygame.image.load("Scarab/walk/right/2.png"),pygame.image.load("Scarab/walk/right/3.png")],
        "walk_left":[pygame.transform.flip(img,True,False) for img in [pygame.image.load("Scarab/walk/right/0.png"),pygame.image.load("Scarab/walk/right/1.png"),pygame.image.load("Scarab/walk/right/2.png"),pygame.image.load("Scarab/walk/right/3.png")]],
        "death_right":[pygame.image.load(f"Scarab/death/right/{i}.png") for i in range(0,4)],
        "death_left":[pygame.transform.flip(img,True,False) for img in [pygame.image.load(f"Scarab/death/right/{i}.png") for i in range(0,4)]],
    }

    enemies=pygame.sprite.Group()
    for _ in range(5):
        x=random.randint(200,800)  
        y=random.randint(200,600)  
        enemy=Enemy(x,y,enemy_images)
        enemies.add(enemy)
    player=Player(200,200)
    player_group=pygame.sprite.Group(player)
    fireball_group=pygame.sprite.Group()
    gift_group=pygame.sprite.Group()

    offset_x,offset_y=-280,-20
    map_x,map_y=offset_x,offset_y
    scroll_speed=4
    clock=pygame.time.Clock()

    while running:
        keys_pressed = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                running=False
            if event.type==pygame.KEYDOWN and event.key==pygame.K_SPACE:
                fireball=Fireball(player.rect.centerx,player.rect.centery,player.direction)
                fireball_group.add(fireball)
                shoot_sound.play()
    
        player.update(keys_pressed)
        fireball_group.update()
        
        dt = clock.get_time()
        enemies.update(player.rect, fireball_group, dt, map_x, map_y)
        
        current_time = pygame.time.get_ticks()
        for enemy in enemies:
            if enemy.alive:
                player_world_x = player.rect.centerx - map_x
                player_world_y = player.rect.centery - map_y
                player_world_rect = pygame.Rect(player_world_x - player.rect.width//2, 
                                            player_world_y - player.rect.height//2, 
                                            player.rect.width, player.rect.height)
                
                if enemy.rect.colliderect(player_world_rect):
                    if current_time - player.last_damage_time > 500:
                        player.hp -= enemy.damage
                        player.last_damage_time = current_time
                        if player.hp <= 0:
                            print("Player died!")
                            running = False

        for enemy in enemies:
            if enemy.death_animation_complete:
                player.kill_count += 1
                if random.random() < 0.6:
                    gift_type = random.choice(["heal", "coin"])
                    # Use enemy's world coordinates directly (not screen coordinates)
                    gift=Gift(enemy.rect.centerx, enemy.rect.centery, gift_type)
                    gift_group.add(gift)
                enemy.respawn()
        

        player_world_x = player.rect.centerx - map_x
        player_world_y = player.rect.centery - map_y
        player_world_rect = pygame.Rect(player_world_x - player.rect.width//2, 
                                        player_world_y - player.rect.height//2, 
                                        player.rect.width, player.rect.height)
        for gift in gift_group:
            # Gift collision using world coordinates
            if gift.rect.colliderect(player_world_rect):
                if gift.type=="heal":
                    player.hp=min(player.max_hp,player.hp+1)
                elif gift.type=="coin":
                    player.coin+=1
                gift.kill()

        new_map_x, new_map_y = map_x, map_y
        if keys_pressed[pygame.K_LEFT]:
            new_map_x += scroll_speed
        if keys_pressed[pygame.K_RIGHT]:
            new_map_x -= scroll_speed
        if keys_pressed[pygame.K_UP]:
            new_map_y += scroll_speed
        if keys_pressed[pygame.K_DOWN]:
            new_map_y -= scroll_speed

        if can_move(new_map_x, new_map_y, player.rect,offset_x,offset_y):
            map_x, map_y = new_map_x, new_map_y
        
        map_x = min(offset_x, max(map_x, SCREEN_WIDTH - MAP_WIDTH+offset_x))
        map_y = min(offset_y, max(map_y, SCREEN_HEIGHT - MAP_HEIGHT+offset_y))

        screen.fill((0,0,0))
        screen.blit(map_img,(map_x,map_y))
        screen.blit(map_img1,(map_x,map_y))
        for enemy in enemies:
            enemy_screen_x = enemy.rect.x + map_x
            enemy_screen_y = enemy.rect.y + map_y
            screen.blit(enemy.image, (enemy_screen_x, enemy_screen_y))
        for gift in gift_group:
            # Draw gifts at their world position adjusted for camera (same as enemies)
            gift_screen_x = gift.rect.x + map_x
            gift_screen_y = gift.rect.y + map_y
            screen.blit(gift.image, (gift_screen_x, gift_screen_y))

        player_group.draw(screen)
        fireball_group.draw(screen)
        bar_width = 200
        bar_height = 20
        x=SCREEN_WIDTH-bar_width-20
        y=20
        pygame.draw.rect(screen, (100,0,0), (x, y, bar_width, bar_height))
        hp_ratio=player.hp/player.max_hp
        current_hp_width = int(bar_width * hp_ratio)
        pygame.draw.rect(screen, (0,255,0), (x, y, current_hp_width, bar_height))
        pygame.draw.rect(screen,(255,255,255),(x,y,bar_width,bar_height),2)
        font=pygame.font.SysFont(None, 24)
        kill_text=font.render(f"Kills: {player.kill_count}",True,(255,255,255))
        screen.blit(kill_text,(SCREEN_WIDTH-150,50))
        coin_text=font.render(f"Coins: {player.coin}",True,(255,255,255))
        screen.blit(coin_text,(SCREEN_WIDTH-150,80))
        pygame.display.flip()
        clock.tick(60)

    # pygame.quit()
    # sys.exit()
    return