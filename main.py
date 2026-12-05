"""Pac-Man-style Pygame Zero game.

This module is designed to be run with Pygame Zero.  Pygame Zero calls
``update()``, ``draw()``, and the event functions automatically.  The level,
actor, collision, and UI logic is kept here so it can be loaded and tested as
a normal Python module.

Run the game from a terminal with:

    pgzrun main.py
"""

TEST_MODE = False

BLOCK_SIZE=24
WORLD_SIZE=20
WIDTH = BLOCK_SIZE * WORLD_SIZE
MAP_HEIGHT = BLOCK_SIZE * WORLD_SIZE     # map area of game
HUD_HEIGHT = 80                           # the stats area of the game is 80px height
HEIGHT = MAP_HEIGHT + HUD_HEIGHT
TITLE="pac-man" 



import random , math

SPEED = 2
GHOST_SPEED = 1
LIFE = 3


#Our spirites
pacman = Actor('pacman_r.png', anchor=('left', 'top'))
pacman.x = pacman.y = 1 * BLOCK_SIZE

pacman.dx , pacman.dy = 0 , 0
pacman.angle = 0

pacman.banner_counter = 0
pacman.banner = None

pacman.food_left = None
pacman.power_up = 5

pacman.score = 0
pacman.level = 1
pacman.lives = LIFE


game_over = False
game_started = False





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
    """Load a numbered level and replace the current world grid.

    The level is read from ``levels\\level-<number>.txt``.  Each character is
    stored as one grid entry.  Dot tiles are counted and saved as
    ``pacman.food_left``; newline characters are removed.

    Args:
        number (int): Level number used to create ``level-<number>.txt``.

    Raises:
        FileNotFoundError: If the requested level file does not exist.

    Example:
        ``load_level(2)`` loads ``levels\\level-2.txt``.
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
                    
                row.append(block)
                if row and row[-1] == '\n':
                    row.pop()
            world.append(row)



def next_level():
    """Advance to the next level, returning to level 1 if it is unavailable.

    Used by ``update()`` after the last food tile is eaten and by test mode
    when the ``N`` key is pressed.  It increments ``pacman.level``, reloads
    the level, recreates the ghosts, and resets the actors.

    Raises:
        FileNotFoundError: The fallback level 1 may raise this if it is missing.

    Example:
        ``next_level()`` moves Pac-Man from level 1 to level 2.
    """
    global  pacman ,world , ghosts , ghost_start_pos 
    world = []
    ghosts = []
    ghost_start_pos = []
    pacman.score = 0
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

    Pygame Zero calls this function for each key press.  Movement keys are
    ignored until the opening countdown has finished.  In test mode, ``N``
    advances to the next level and ``G`` restarts the game after game over.

    Args:
        key: Pygame key constant representing the key press.

    Example:
        Pygame Zero calls ``on_key_down(keys.LEFT)`` for a left-arrow press.
    """
    if key == keys.G and game_over:
        play_again()
        return

    if not game_started:
        return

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


def on_key_up(key):
    """Stop Pac-Man's movement along an axis when its key is released.

    Pygame Zero calls this function for each key release.

    Args:
        key: Pygame key constant representing the key release.

    Example:
        Pygame Zero calls ``on_key_up(keys.LEFT)`` when the left arrow is released.
    """
    if key in (keys.LEFT, keys.RIGHT):
        pacman.dx = 0
    if key in (keys.UP, keys.DOWN):
        pacman.dy = 0



def wrap_around(mini, val, maxi):
    """Wrap a coordinate between the minimum and maximum boundaries.

    This helper is used by ``move_entity()`` to make actors leave one side of
    the map and appear at the opposite side.

    Args:
        mini (int): Minimum coordinate.
        val (int): Current coordinate.
        maxi (int): Maximum coordinate.

    Returns:
        int: The wrapped coordinate.

    Example:
        ``wrap_around(0, 481, 480)`` returns ``0``.
    """
    if val < mini: return maxi
    elif val > maxi: return mini
    else: return val


def bro_block_ahead(entity , dx , dy):
    """Get the world tiles around an entity's proposed next position.

    The entity's pixel position is converted to grid coordinates.  Adjacent
    tiles are included when the entity overlaps more than one block.
    ``move_entity()`` uses this result to prevent movement through ``=`` walls.

    Args:
        entity: Actor whose position should be checked.
        dx (int): Horizontal movement offset in pixels.
        dy (int): Vertical movement offset in pixels.

    Returns:
        list[str]: World tiles near the target position.

    Example:
        ``bro_block_ahead(pacman, pacman.dx, 0)`` checks horizontal tiles.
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

    The entity moves only on axes whose proposed block list does not contain
    ``=``.  Coordinates are wrapped around the map, and Pac-Man's image angle
    is updated to match the direction of the last successful movement.
    ``update()`` calls this for Pac-Man and every ghost.

    Args:
        entity: Actor to move.

    Returns:
        bool: True if the entity changed position; otherwise, False.

    Example:
        ``move_entity(pacman)`` moves Pac-Man using ``pacman.dx`` and
        ``pacman.dy``.
    """
    oldx , oldy = entity.x , entity.y

    if "=" not in bro_block_ahead(entity , entity.dx , 0):
        entity.x += entity.dx 
    if "=" not in bro_block_ahead(entity , 0 , entity.dy):
        entity.y += entity.dy 
        

    entity.x = wrap_around(0 , entity.x , WIDTH)
    entity.y = wrap_around(0 , entity.y , MAP_HEIGHT)

    moved = (oldx != entity.x or oldy != entity.y)
    
    #Costume change for pacman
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


def new_ghost_direction(spirit , speed):
    """Assign a random horizontal and vertical direction to a ghost.

    During a power-up, the ghost chooses a direction away from Pac-Man and
    moves at 1.5 times the supplied speed.  Otherwise, each axis receives a
    random positive or negative direction.  ``make_ghost_actors()`` and
    ``update()`` use this when a ghost needs a new direction.

    Args:
        spirit: Ghost actor to update.
        speed (int): Movement speed for each axis.

    Example:
        ``new_ghost_direction(g, GHOST_SPEED)`` gives ghost ``g`` a movement
        direction.
    """
    
    if pacman.power_up:
        spirit.dx = math.copysign(speed*1.5, spirit.x - pacman.x)
        spirit.dy = math.copysign(speed*1.5, spirit.y - pacman.y)
    else:
        spirit.dx = random.choice([-speed,speed])
        spirit.dy = random.choice([-speed,speed])



def eat_food():
    """Process the tile at Pac-Man's current grid position.

    A dot (``.``) is removed and awards 1 point.  An apple (``*``) activates
    the power-up for 45 timer ticks, shows a banner, scares every ghost, and
    awards 5 points.  Strawberries (``=``) remain walls and are not eaten.
    ``update()`` calls this function after every Pac-Man movement attempt.

    Example:
        ``eat_food()`` checks Pac-Man's current position and updates ``world``
        and ``pacman`` state as needed.
    """
    
    int_x , int_y = int( pacman.x//BLOCK_SIZE) , int( pacman.y//BLOCK_SIZE)
    
    x0 = int_x % WORLD_SIZE
    y0 = int_y % WORLD_SIZE
    
    if world[y0][x0] == ".":
        world[y0][x0] = " "
        pacman.food_left -= 1
        pacman.score += 1
        
    elif world[y0][x0] == "*":
        world[y0][x0] = " "
        
        pacman.power_up = 45
        
        set_banner("Power UP!" , 5)
        
        for g in ghosts: new_ghost_direction(g ,  GHOST_SPEED)
        pacman.score +=5
        
        
        
def reset_entity():
    """Reset Pac-Man and every ghost to its starting position.

    Used after losing a life and before beginning a level.  Pac-Man's position
    and velocity are reset, while each ghost is matched to its saved starting
    grid coordinate.

    Example:
        ``reset_entity()`` is called by ``game_lost()`` after a life remains.
    """
    pacman.x = pacman.y = 1 * BLOCK_SIZE  # 1.5 * BLOCK_SIZE
    pacman.dx = pacman.dy = 0
    
    # Move the respective ghost is [ghosts] to og position in [ghost_start_pos]
    for g , (x,y) in zip(ghosts , ghost_start_pos):
        g.x = x * BLOCK_SIZE
        g.y = y * BLOCK_SIZE
        
        
def set_banner(message, count):
    """Set text and its display duration in the shared Pac-Man banner state.

    Args:
        message (str): Text to display on the game screen.
        count (int): Number of periodic timer ticks to display the text.

    Example:
        ``set_banner("Power UP!", 5)`` shows that message for five ticks.
    """
    pacman.banner = message
    pacman.banner_counter = count
        
        
def update():
    """Run one Pygame Zero game update step.

    Pygame Zero calls this automatically about 60 times per second.  The
    function moves Pac-Man and the ghosts, processes food, advances levels,
    changes ghost directions, and handles ghost collisions.

    No arguments are needed, and no return value is produced.
    """
    
    if game_over or not game_started:
        return  # Skip updates if the game is over

    move_entity(pacman)
    eat_food()
    
    if pacman.food_left == 0:
        next_level()

    for g in ghosts:
        if not move_entity(g):
            new_ghost_direction(g, GHOST_SPEED)
            
        if g.colliderect(pacman):
            # Eating the Ghost if Pacman is powered
            if pacman.power_up > 10 :
                g_index = ghosts.index(g)
                
                x_og , y_og = ghost_start_pos[g_index]
                g.x = x_og * BLOCK_SIZE
                g.y = y_og * BLOCK_SIZE
                
                pacman.score += 50
                
            else: 
                game_lost()  # Pass the current pressed keys to game_lost
            


   
 
ghosts = []

# Where do the ghosts start?
ghost_start_pos = []

def make_ghost_actors():
    """Create ghost actors from markers in the loaded world.

    Scans ``world`` for ghost letters, creates the matching ``Actor``, gives
    it an initial direction, saves its start coordinate, and replaces the
    world marker with an empty tile.

    Example:
        ``make_ghost_actors()`` is called after ``load_level()``.
    """
    for y , row in enumerate(world):
        
            for x , block in enumerate(row):
                image = char_to_image.get(block , None)
                
                if image and block in ('G','g','B','b'):
                    
                    g = Actor( char_to_image.get(block) , (x * BLOCK_SIZE , y * BLOCK_SIZE) , anchor=('left','top'))
                    g.old_image = g.image
                    
                    new_ghost_direction(g , GHOST_SPEED)

                    ghosts.append(g)
                    ghost_start_pos.append((x,y))
                    world[y][x] = ' '



load_level(1)
make_ghost_actors()



def play_again():
    """Restart the complete game at level 1.

    Replaces Pac-Man and the ghost lists, resets stats and lives, loads level
    1, recreates the ghosts, and starts the countdown.  It is used from
    ``on_key_down()`` after a game-over screen receives the ``G`` key.

    Example:
        Pressing ``G`` after game over calls ``play_again()``.
    """
    global pacman, ghosts, ghost_start_pos, world, game_over
    ghosts = []
    ghost_start_pos = []
    world = []
    pacman = Actor('pacman_r.png', anchor=('left', 'top'))
    pacman.x = pacman.y = 1 * BLOCK_SIZE
    pacman.dx = pacman.dy = 0
    pacman.food_left = None
    pacman.banner = None
    pacman.banner_counter = 0
    pacman.power_up = 0
    pacman.score = 0
    pacman.level = 1
    pacman.lives = LIFE
    game_over = False
    load_level(1)
    make_ghost_actors()
    start_countdown()
    
    

def game_lost():
    """Subtract a life after Pac-Man collides with a non-powered ghost.

    Shows a banner while lives remain, resets all actors after a life loss,
    or sets ``game_over`` when the final life is lost.

    Example:
        ``game_lost()`` is called by ``update()`` on a fatal ghost collision.
    """
    global game_over
    
    if pacman.lives > 1 :set_banner("Ouch!", 5)
    
    pacman.lives -= 1       # THE LIFE system is pacman if ghost collide to it
    
    if pacman.lives <= 0:
       game_over = True
    else:
        reset_entity()
    
    
    
    
def game_stats():
    """Draw the level, score, remaining food, and Pac-Man life icons.

    Pygame Zero calls this from ``draw()``.  It writes text in the 80-pixel HUD
    below the map and blits one Pac-Man image for each remaining life.

    Example:
        ``game_stats()`` reads and displays ``pacman.level``,
        ``pacman.score``, ``pacman.food_left``, and ``pacman.lives``.
    """
    screen.draw.text(f"Level: {pacman.level}", (16, MAP_HEIGHT + 8), fontsize=22, color="white")
    screen.draw.text(f"Score: {pacman.score}", (250, MAP_HEIGHT + 8), fontsize=22, color="white")
    screen.draw.text(f"Food Left: {pacman.food_left}", (16, MAP_HEIGHT + 43), fontsize=22, color="white")
    screen.draw.text("Lives:", (250, MAP_HEIGHT + 43), fontsize=22, color="white")
    for life in range(pacman.lives):
        screen.blit("pacman_r.png", (320 + life * 24, MAP_HEIGHT + 43))
    


def draw():
    """Draw the complete Pygame Zero game frame.

    Pygame Zero calls this automatically.  The function clears the screen,
    draws world tiles, actors, HUD statistics, the active banner, and the
    game-over controls.  Movement and state changes are handled by
    ``update()`` instead.
    """
    screen.clear()

    for y , row in enumerate(world):
        for x , block in enumerate(row):
            image = char_to_image.get(block , None)
            if image:
                screen.blit(char_to_image.get(block),(x * BLOCK_SIZE , y * BLOCK_SIZE))
                

    pacman.draw()
    
    for g in ghosts: g.draw()

    game_stats()

    if pacman.banner and pacman.banner_counter > 0:
        screen.draw.text(pacman.banner, center=(WIDTH/2, HEIGHT/2),color="red" ,fontsize=120) 
    
    if game_over:
        screen.draw.text("Game Over!",
                                center=(WIDTH//2, HEIGHT//2)
                                , fontsize=50, color="red")
                
        screen.draw.text("Press G to play again!", center=(WIDTH//2, HEIGHT//2 + 50), fontsize=30, color="white")




def alternate( value , image1 , image2):
    """Switch one of two values to the other value.

    Used to alternate ghost costumes between blue and flashing white during
    the final seconds of a power-up.

    Args:
        value: Current value to compare.
        image1: First alternative value.
        image2: Second alternative value.

    Returns:
        object: ``image2`` when ``value`` equals ``image1``; otherwise
        ``image1``.

    Example:
        ``alternate(blue, blue, white)`` returns ``white``.
    """
    if value == image1: return image2
    else : return image1



def periodic():
    """Update timed banners and power-up state.

    Pygame Zero calls this function every 0.2 seconds.  It reduces the banner
    counter and power-up timer, alternates ghost images during the final
    power-up seconds, and restores each ghost's normal image when the effect
    ends.

    No arguments are needed, and no return value is produced.
    """
    if pacman.banner_counter > 0:
        pacman.banner_counter -= 1

    if pacman.power_up > 0:
        pacman.power_up -= 1
        
        if pacman.power_up > 10:
            # The blue version for fleeing ghosts
            for g in ghosts: g.image = "./ghosts/blue_ghost.png"
        else:
            # Flash for the last few seconds - the effect goes om
            for g in ghosts: g.image = alternate(g.image , "./ghosts/blue_ghost.png" , "./ghosts/white_ghost.png")
        
        if pacman.power_up == 0:
            for g in ghosts: g.image = g.old_image
        

def show_countdown_one():
    """Set the countdown banner to ``1``.

    It is scheduled by ``start_countdown()`` one second after the countdown
    begins.
    """
    set_banner("1", 5)


def show_countdown_go():
    """Set the countdown banner to ``GO!``.

    It is scheduled by ``start_countdown()`` two seconds after the countdown
    begins.
    """
    set_banner("GO!", 5)


def start_game():
    """Enable normal gameplay and remove the countdown banner.

    Pygame Zero schedules this function three seconds after
    ``start_countdown()``.  It sets ``game_started`` to ``True``.
    """
    global game_started
    game_started = True
    pacman.banner = None
    pacman.banner_counter = 0


def start_countdown():
    """Start the opening 2, 1, GO! countdown.

    Sets gameplay to inactive, displays ``2``, and schedules
    ``show_countdown_one()``, ``show_countdown_go()``, and ``start_game()``
    after 1, 2, and 3 seconds respectively.  It is called at startup and
    after ``play_again()``.
    """
    
    global game_started
    
    game_started = False
    
    set_banner("2", 5)
    clock.schedule_unique(show_countdown_one, 1.0)
    clock.schedule_unique(show_countdown_go, 2.0)
    clock.schedule_unique(start_game, 3.0)


clock.schedule_interval(periodic, 0.2)
start_countdown()