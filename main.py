
BLOCK_SIZE=32
WORLD_SIZE=20
WIDTH = BLOCK_SIZE * WORLD_SIZE
HEIGHT = BLOCK_SIZE * WORLD_SIZE
TITLE="pac-man" 

import random

SPEED = 2
GHOST_SPEED = 1


#Our spirites
pacman = Actor('pacman_r.png' , anchor=('left','top'))
pacman.x = pacman.y = 1 * BLOCK_SIZE
pacman.dx , pacman.dy = 0 , 0



world = []


def load_level(number):
    file = f"level-{number}.txt"
    
    with open(file , "r") as f:
        for line in f:
            row = []
            for block in line:
                row.append(block)
                if row and row[-1] == '\n':
                     row.pop()
            world.append(row)



def on_key_down(key):
    if key == keys.LEFT:
        pacman.dx -= 1
        pacman.image = 'pacman_l.png'
    if key == keys.RIGHT:
        pacman.dx += 1
        pacman.image = 'pacman_r.png'
    if key == keys.UP:
        pacman.dy -= 1
        pacman.image = 'pacman_u.png'
    if key == keys.DOWN:
        pacman.dy += 1
        pacman.image = 'pacman_d.png'
    
def on_key_up(key):
    if key in (keys.LEFT, keys.RIGHT):
        pacman.dx = 0
    if key in (keys.UP, keys.DOWN):
        pacman.dy = 0
        
        
#1. Wrap the sprites around, so that if they go off one side of the screen, they come back on the other side.
def wrap_around(mini, val, maxi):
    if val < mini: return maxi
    elif val > maxi: return mini
    else: return val

        
"""IMP function:"""
def bro_block_ahead(entity , dx , dy):
    """Return a list of tiles at this position + (dx,dy)"""
    
    # Here's where we want to move to
    x = entity.x + dx 
    y = entity.y + dy
    
    # Find integer block pos, using floor (so 4.7 becomes 4)
    int_x , int_y = int( x//BLOCK_SIZE) , int( y//BLOCK_SIZE)
    

    # Remainder let's us check adjacent blocks
    rx , ry = x%BLOCK_SIZE , y%BLOCK_SIZE
    
    # 2. Keep in bounds of world
    if int_x == WORLD_SIZE-1: rx = 0
    if int_y == WORLD_SIZE-1: ry = 0
  
      
    blocks = [world[int_y][int_x]]         # pos of point where pacman need to go
    
    if rx: blocks.append(world[int_y][int_x+1])             # block right to the above mark position
    if ry: blocks.append(world[int_y+1][int_x])             # block below to the above mark position
    if rx and ry: blocks.append(world[int_y+1][int_x+1])    # diagonally right/below depending upon the remainders.
    
    return blocks


def move_entity( entity ):
    # Record current pos so we can see if the sprite moved
    oldx , oldy = entity.x , entity.y
    
     # To go in direction (dx, dy) check for no walls    
    if "=" not in bro_block_ahead(entity , entity.dx , 0):
        entity.x += entity.dx 
    if "=" not in bro_block_ahead(entity , 0 , entity.dy):
        entity.y += entity.dy 
        
    # Make entity in world map 
    entity.x = wrap_around(0 , entity.x , WIDTH)
    entity.y = wrap_around(0 , entity.y , HEIGHT)
    
    # return if enity stop or not
    return oldx == entity.x or oldy == entity.y


def change_random_direction(spirit , speed):
    # Random direction
    spirit.dx = random.choice([-speed,speed])
    spirit.dy = random.choice([-speed,speed])

   
def update():
    # To go in direction (dx, dy) check for no walls    
    move_entity(pacman)
   
    # Automate the ghost movement , but check for no walls
    for g in ghosts: 
        if move_entity(g):
            change_random_direction(g , GHOST_SPEED)


   
 
ghosts = []

def make_ghost_actors():
     for y , row in enumerate(world):
            for x , block in enumerate(row):
                image = char_to_image.get(block , None)
                if image and block in ('G','g'):
                    g = Actor( char_to_image.get(block) , (x * BLOCK_SIZE , y * BLOCK_SIZE) , anchor=('left','top'))
                    
                    change_random_direction(g , GHOST_SPEED)

                    ghosts.append(g)

                    # Now we have the ghost sprite we don't need this block
                    world[y][x] = '.'



char_to_image = {
    '.' : './other/dot.png',
    '=': './other/strawberry.png',
    '*' : './other/apple.png',
    'G' : './ghosts/pinky.png',
    'g' : './ghosts/inky.png'
}




load_level(1)
make_ghost_actors()  # making ghot seperate as


"""" THE draw()  repeats every 60 sec to continuosly draw images"""
def draw():
    
    screen.clear()
    
    for y , row in enumerate(world):
        for x , block in enumerate(row):
            image = char_to_image.get(block , None)
            if image:
                screen.blit(char_to_image.get(block),(x * BLOCK_SIZE , y * BLOCK_SIZE))
    
   
    pacman.draw()
    
    for g in ghosts: g.draw()
    
    on_key_down(keyboard)
    on_key_up(keyboard)
    update()
   

 