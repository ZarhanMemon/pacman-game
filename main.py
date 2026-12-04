TEST_MODE = True

BLOCK_SIZE=24
WORLD_SIZE=20
WIDTH = BLOCK_SIZE * WORLD_SIZE
MAP_HEIGHT = BLOCK_SIZE * WORLD_SIZE     # map area of game
HUD_HEIGHT = 80                           # the stats area of the game is 80px height
HEIGHT = MAP_HEIGHT + HUD_HEIGHT
TITLE="pac-man" 



import random

SPEED = 2
GHOST_SPEED = 1

LIFE = 3


#Our spirites
pacman = Actor('pacman_r.png' , anchor=('left','top'))   # remove anchor give problem
pacman.x = pacman.y = 1 * BLOCK_SIZE                     # 1.5 * BLOCK_SIZE

pacman.dx , pacman.dy = 0 , 0

pacman.food_left = None
pacman.power_up = 0
pacman.level = 1
pacman.lives = LIFE
game_over = False





char_to_image = {
    '.' : './other/dot.png',
    '=': './other/strawberry.png',
    '*' : './other/apple.png',
    'G' : './ghosts/pinky.png',
    'g' : './ghosts/inky.png',
    'B' : './ghosts/blinky.png',
    'b' : './ghosts/clyde.png',
}




def load_level(number):
    """Load a level from a text file into the world grid.
        -> Calculate the number of food items in the level and store it in pacman.food_left.
    Args:
    
        number (int): Level number used to build the level filename.
    """
    
    global world
    
    world = []
    file = f"levels\\level-{number}.txt"
    pacman.food_left = 0
    pacman.power_up = 0
    
    with open(file , "r") as f:
        for line in f:
            row = []
            for block in line:
                
                if block == ".": pacman.food_left += 1
                elif block == "*": pacman.power_up += 1
                    
                row.append(block)
                if row and row[-1] == '\n':
                    row.pop()
            world.append(row)



def next_level():
    """Advance to the next level, returning to level 1 if it is unavailable.

    Reloads the level, recreates its ghosts, and resets the actors.
    """
    global  world , ghosts , ghost_start_pos
    world = []
    ghosts = []
    ghost_start_pos = []
    
    pacman.level += 1
    try:
        load_level(pacman.level)
    except FileNotFoundError:
        pacman.level = 1
        load_level(pacman.level)
    
    make_ghost_actors()
    
    reset_entity()
    


def on_key_down(key):
    """Set Pac-Man's movement direction and image for a pressed key.

    Args:
        key: Pygame key constant representing the key press.
    """
    if key == keys.LEFT:
        pacman.image = 'pacman_l.png'
        pacman.dx = -SPEED
    if key == keys.RIGHT:
        pacman.image = 'pacman_r.png'
        pacman.dx = SPEED
    if key == keys.UP:
        pacman.image = 'pacman_u.png'
        pacman.dy = -SPEED
    if key == keys.DOWN:
        pacman.image = 'pacman_d.png'
        pacman.dy = SPEED
        
        
    if TEST_MODE : 
        if key == keys.N :
            next_level()          # Load the next level for testing purposes

    
    if key == keys.G and game_over:
            play_again()
    
    
    
def on_key_up(key):
    """Stop Pac-Man's movement along an axis when its key is released.

    Args:
        key: Pygame key constant representing the key release.
    """
    if key in (keys.LEFT, keys.RIGHT):
        pacman.dx = 0
    if key in (keys.UP, keys.DOWN):
        pacman.dy = 0



def wrap_around(mini, val, maxi):
    """Wrap a coordinate between the minimum and maximum boundaries.

    Args:
        mini (int): Minimum coordinate.
        val (int): Current coordinate.
        maxi (int): Maximum coordinate.

    Returns:
        int: The wrapped coordinate.
    """
    if val < mini: return maxi
    elif val > maxi: return mini
    else: return val


def bro_block_ahead(entity , dx , dy):
    """Get the world tiles occupied around an entity's next position.

    Args:
        entity: Actor whose position should be checked.
        dx (int): Horizontal wantogo movement offset.
        dy (int): Vertical wantogo movement offset.

    Returns:
        list[str]: World tiles near the target position.
    """
    
    # Here's where we want to move to, bit of rounding to
    # ensure we get the exact pixel position
    x = int(round(entity.left)) + dx    
    y = int(round(entity.top)) + dy

    int_x , int_y = int( x//BLOCK_SIZE) , int( y//BLOCK_SIZE)

    rx , ry = x%BLOCK_SIZE , y%BLOCK_SIZE

    if int_x == WORLD_SIZE-1: rx = 0
    if int_y == WORLD_SIZE-1: ry = 0

    x0 = int_x % WORLD_SIZE
    y0 = int_y % WORLD_SIZE
    x1 = (int_x + 1) % WORLD_SIZE
    y1 = (int_y + 1) % WORLD_SIZE

    blocks = [world[y0][x0]]

    if rx: blocks.append(world[y0][x1])
    if ry: blocks.append(world[y1][x0])
    if rx and ry: blocks.append(world[y1][x1])

    return blocks


def move_entity( entity ):
    """Move an entity while preventing it from entering blocked tiles.

    Args:
        entity: Actor to move.

    Returns:
        bool: True if the entity changed position; otherwise, False.
    """
    oldx , oldy = entity.x , entity.y

    if "=" not in bro_block_ahead(entity , entity.dx , 0):
        entity.x += entity.dx 
    if "=" not in bro_block_ahead(entity , 0 , entity.dy):
        entity.y += entity.dy 
        

    entity.x = wrap_around(0 , entity.x , WIDTH)
    entity.y = wrap_around(0 , entity.y , MAP_HEIGHT)

    moved = (oldx != entity.x or oldy != entity.y)
    
    # #Costume change for pacman
    # if moved and entity == pacman:
    #     a = 0
    #     if oldx < entity.x:
    #         a = 0      # p -> _ : 0deg
    #     elif oldy < entity.y:
    #         a = 90      #  ^ p : 90 deg
    #     elif oldx > entity.x: 
    #         a = 180     #  _ <- p : 180deg
    #     elif oldy > entity.y: 
    #         a = 270     # down of p : 270deg
        
    #     entity.angle = a         # move the pacman acc angle
    
    return moved


def change_random_direction(spirit , speed):
    """Assign a random horizontal and vertical direction to a ghost.

    Args:
        spirit: Ghost actor to update.
        speed (int): Movement speed for each axis.
    """
    spirit.dx = random.choice([-speed,speed])
    spirit.dy = random.choice([-speed,speed])


def eat_food():
    """Enables eating of "." by pacman , and updating at each eat of pacman.food_left
    
    -> Same mapping the map block interms of world array
    """
    
    int_x , int_y = int( pacman.x//BLOCK_SIZE) , int( pacman.y//BLOCK_SIZE)
    
    x0 = int_x % WORLD_SIZE
    y0 = int_y % WORLD_SIZE
    
    if world[y0][x0] == ".":
        pacman.food_left -= 1
        world[y0][x0] = " "
        
        
def reset_entity():
    """Reset Pac-Man and return each ghost to its saved starting position."""
    pacman.x = pacman.y = 1 * BLOCK_SIZE  # 1.5 * BLOCK_SIZE
    pacman.dx = pacman.dy = 0
    
    # Move the respective ghost is [ghosts] to og position in [ghost_start_pos]
    for g , (x,y) in zip(ghosts , ghost_start_pos):
        g.x = x * BLOCK_SIZE
        g.y = y * BLOCK_SIZE
        
        
def update():
    """Update Pac-Man and all ghost actors for the current frame."""
    
    if game_over:
        return  # Skip updates if the game is over

    move_entity(pacman)
    eat_food()
    
    if pacman.food_left == 0:
        next_level()

    for g in ghosts:
        if not move_entity(g):
            change_random_direction(g, GHOST_SPEED)
            
        if g.colliderect(pacman):
            game_lost()  # Pass the current pressed keys to game_lost
            


   
 
ghosts = []

# Where do the ghosts start?
ghost_start_pos = []

def make_ghost_actors():
    """Create ghost actors from ghost markers in the loaded world."""
    for y , row in enumerate(world):
        
            for x , block in enumerate(row):
                image = char_to_image.get(block , None)
                
                if image and block in ('G','g','B','b'):
                    g = Actor( char_to_image.get(block) , (x * BLOCK_SIZE , y * BLOCK_SIZE) , anchor=('left','top'))

                    change_random_direction(g , GHOST_SPEED)

                    ghosts.append(g)
                    ghost_start_pos.append((x,y))
                    world[y][x] = ' '



load_level(1)
make_ghost_actors()



def play_again():
    """Restart the game at level 1 with fresh actors and reset game stats."""
    global pacman, ghosts, ghost_start_pos, world, game_over
    ghosts = []
    ghost_start_pos = []
    world = []
    pacman = Actor('pacman_r.png', anchor=('left', 'top'))
    pacman.x = pacman.y = 1 * BLOCK_SIZE
    pacman.dx = pacman.dy = 0
    pacman.food_left = None
    pacman.power_up = 0
    pacman.level = 1
    pacman.lives = LIFE
    game_over = False
    load_level(1)
    make_ghost_actors()
    
    

def game_lost():
    """Remove a life and either end the game or reset the actors."""
    global game_over
    
    pacman.lives -= 1       # THE LIFE system is pacman if ghost collide to it
    if pacman.lives <= 0:
       game_over = True
    else:
        reset_entity()
    
    
def game_stats():
    """Display the current game statistics on the screen."""
    screen.draw.text(f"Level: {pacman.level}", (10, MAP_HEIGHT + 10), fontsize=30, color="white")
    screen.draw.text(f"Food Left: {pacman.food_left}", (10, MAP_HEIGHT + 35), fontsize=30, color="white")
    screen.draw.text("Lives:", (10,  MAP_HEIGHT + 56), fontsize=30, color="white")
    for life in range(pacman.lives):
        screen.blit("pacman_r.png", (76 + life * 22, MAP_HEIGHT + 57))    
    

def draw():
    """Draw the current game frame and process movement updates."""
    screen.clear()

    for y , row in enumerate(world):
        for x , block in enumerate(row):
            image = char_to_image.get(block , None)
            if image:
                screen.blit(char_to_image.get(block),(x * BLOCK_SIZE , y * BLOCK_SIZE))
                

    pacman.draw()
    
    for g in ghosts: g.draw()

    game_stats()
    
    if game_over:
        screen.draw.text("Game Over!",
                                center=(WIDTH//2, HEIGHT//2)
                                , fontsize=50, color="red")
                
        screen.draw.text("Press G to play again!", center=(WIDTH//2, HEIGHT//2 + 50), fontsize=30, color="white")


