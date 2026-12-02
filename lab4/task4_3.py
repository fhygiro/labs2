import pygame
from random import randint

WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

class Field:
    def __init__(self, random=False):
        self.field = [[0 for _ in range(10)] for _ in range(10)]
        self.ships = [[1, 1, 1, 1],
                      [1, 1, 1], [1, 1, 1],
                      [1, 1], [1, 1], [1, 1],
                      [1], [1], [1], [1]]
        
        self.neighbors_directions = [(-1, -1), (0, -1), (1, -1),
                            (-1,  0),          (1,  0),
                            (-1,  1), (0,  1), (1,  1)]

        self.ship_directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        self.ships_coords = []
        self.start_coords = []
        self.count_ships_to_set = 20
        self.alive = 0

        if random:
            self.random_conf()

    def random_conf(self):
        self.alive = 20
        for ship in self.ships:
            accept = [False, False, False]

            while not all(accept):
                direction = self.ship_directions[randint(0, 3)]
                random_coords = (randint(0, 9), randint(0, 9))
                ship_coords = [(random_coords[0] + direction[0] * i,
                                random_coords[1] + direction[1] * i)
                                for i in range(len(ship))]

                accept = [False, False, False]

                for x, y in ship_coords:
                    if not (0 <= x <= 9) or not (0 <= y <= 9):
                        break
                else:
                    accept[0] = True

                if accept[0]:
                    for coord in ship_coords:
                        scan = self.field[coord[1]][coord[0]]
                        if scan != 0:
                            break
                    else:
                        accept[1] = True
                    
                if accept[1]:
                    for coord in ship_coords:
                        neighbors_coord = [(neighbor_direction[0] + coord[0],
                                            neighbor_direction[1] + coord[1])
                                            for neighbor_direction in self.neighbors_directions]
                        
                        neighbors = [self.field[y][x] for x, y in neighbors_coord
                                     if (0 <= x <= 9) and (0 <= y <= 9)]
                        if neighbors.count(1) != 0:
                            break
                    else:
                        accept[2] = True

            self.ships_coords.append(ship_coords)
            for coords in ship_coords:
                self.field[coords[1]][coords[0]] = 1

            self.start_coords = [ship.copy() for ship in self.ships_coords]

    def correct_ships(self):
        structures = []
        cells_coords = []
        for y in range(10):
            for x in range(10):
                if self.field[y][x] == 1 and (x, y) not in cells_coords:
                    ship_coord = []
                    ship_coord.append((x, y))
                    extension_coords = [(coords[0] + x, coords[1] + y) for coords in self.ship_directions]
                    extension = [self.field[dy][dx]
                                  if 0 <= dx <= 9 and 0 <= dy <= 9 else 0  
                                  for dx, dy in extension_coords]

                    if extension.count(1) > 2:
                        return False

                    if extension.count(1) == 0:
                        structures.append([1])
                        cells_coords.extend(ship_coord)
                        self.ships_coords.append(ship_coord)
                        self.alive += len(ship_coord)
                        continue

                    if (extension[0] or extension[1]) and not extension[2] and not extension[3]:
                        left_x = x - 1
                        while 0 <= left_x <= 9 and self.field[y][left_x] == 1:
                            ship_coord.append((left_x, y))
                            left_x -= 1
                        right_x = x + 1
                        while 0 <= right_x <= 9 and self.field[y][right_x] == 1:
                            ship_coord.append((right_x, y))
                            right_x += 1

                    if (extension[2] or extension[3]) and not extension[0] and not extension[1]:
                        bottom_y = y - 1
                        while 0 <= bottom_y <= 9 and self.field[bottom_y][x] == 1:
                            ship_coord.append((x, bottom_y))
                            bottom_y -= 1
                        top_y = y + 1
                        while 0 <= top_y <= 9 and self.field[top_y][x] == 1:
                            ship_coord.append((x, top_y))
                            top_y += 1

                    structures.append([1 for _ in range(len(ship_coord))])
                    cells_coords.extend(ship_coord)
                    self.ships_coords.append(ship_coord)
                    self.alive += len(ship_coord)

        self.start_coords = [ship.copy() for ship in self.ships_coords]
        return True if sorted(structures) == sorted(self.ships) else False


    def shot(self, x, y):
        for ship_coord in self.ships_coords:
            if (x, y) in ship_coord:
                ship_coord.remove((x, y))
                self.alive -= 1
                
                if len(ship_coord) > 0:
                    self.field[y][x] = -1
                else:
                    for ship in self.start_coords:
                        if (x, y) in ship:
                            for dx, dy in ship:
                                self.field[dy][dx] = -2

                return len(ship_coord)
            
        self.field[y][x] = -3
        return -1

class Bot:
    def __init__(self, user_field):
        self.field = Field(random=True)
        self.user_field = user_field
        self.count_user_ships = 20
        self.bot_map = [[-2 for _ in range(10)] for _ in range(10)]
        self.last_hit = None
        self.first_hit = None
        self.priority = False
        self.id_dir = 0
        self.dir_of_enemy_ship = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        self.first_direction_checked = False

    def step(self):
            def neighbor_exec(x, y, neighbors_directions):
                neighbors_coord = [(neighbor_direction[0] + x,
                                    neighbor_direction[1] + y)
                                    for neighbor_direction in neighbors_directions
                                    if (0 <= neighbor_direction[0] + x <= 9 and
                                    0 <= neighbor_direction[1] + y <= 9)]
                
                for coord in neighbors_coord:
                    if self.bot_map[coord[1]][coord[0]] == -2:
                        self.bot_map[coord[1]][coord[0]] = -1

            if self.last_hit is None:
                rand_x = randint(0, 9)
                rand_y = randint(0, 9)
                while self.bot_map[rand_y][rand_x] != -2:
                    rand_x = randint(0, 9)
                    rand_y = randint(0, 9)

                shot = self.user_field.shot(rand_x, rand_y)
                self.bot_map[rand_y][rand_x] = shot

                if shot == 0:
                    neighbor_exec(rand_x, rand_y, self.field.neighbors_directions)
                    self.last_hit = None
                    self.first_hit = None
                    self.count_user_ships-=1

                    return True

                if shot == -1:
                    self.last_hit = None
                    self.first_hit = None
                    return False

                if shot > 0:
                    self.last_hit = (rand_x, rand_y)
                    self.first_hit = self.last_hit
                    diagonal_directions = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
                    neighbor_exec(rand_x, rand_y, diagonal_directions)
                    self.count_user_ships-=1
                    return True

            else:
                hit = (self.last_hit[0] + self.dir_of_enemy_ship[self.id_dir][0],
                       self.last_hit[1] + self.dir_of_enemy_ship[self.id_dir][1])
                
                if 0 <= hit[0] <= 9 and 0 <= hit[1] <= 9 and self.bot_map[hit[1]][hit[0]] == -2:
                    shot = self.user_field.shot(hit[0], hit[1])
                    
                    if shot == -1:
                        if self.first_direction_checked:
                            self.last_hit = self.first_hit
                            self.id_dir = self.id_dir ^ 1
                        else:
                            self.id_dir+=1

                        self.bot_map[hit[1]][hit[0]] = -1

                        return False

                    elif shot == 0:
                        self.last_hit = None
                        self.first_hit = None
                        self.first_direction_checked = False
                        self.id_dir = 0
                        self.bot_map[hit[1]][hit[0]] = 0
                        neighbor_exec(hit[0], hit[1], self.field.neighbors_directions)
                        self.count_user_ships-=1

                        return True

                    else:
                        if hit[0] - self.last_hit[0] > 0:
                            self.id_dir = 0
                        elif hit[0] - self.last_hit[0] < 0:
                            self.id_dir = 1
                        elif hit[1] - self.last_hit[1] > 0:
                            self.id_dir = 2
                        elif hit[1] - self.last_hit[1] < 0:
                            self.id_dir = 3

                        self.bot_map[hit[1]][hit[0]] = shot
                        self.last_hit = hit
                        self.first_direction_checked = True
                        self.count_user_ships-=1

                    if shot != -1:
                        return True
                    
                else:
                    if self.first_direction_checked:
                        self.last_hit = self.first_hit
                        self.id_dir = self.id_dir ^ 1
                    else:
                        self.id_dir+=1
                        self.step()

class Game:
    def __init__(self):
        self.user_field = Field()
        self.bot = Bot(self.user_field)
        self.WINDOW_WIDTH = 1000
        self.WINDOW_HEIGHT = 1000
        self.MARGIN = 50
        self.cell_size = (self.WINDOW_WIDTH // 2 - 2 * self.MARGIN) // 10
        self.is_running = False
        self.user_step = True
        self.bot_explored_cells = []
        self.correct = False
        self.win = None

        pygame.init()
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))

    def restart(self):
        self.user_field = Field()
        self.bot = Bot(self.user_field)
        self.is_running = False
        self.user_step = True
        self.bot_explored_cells = []
        self.correct = False
        self.win = None

    def draw(self):
        self.screen.fill(BLACK)

        for y in range(10):
            for x in range(10):
                rect_user = pygame.Rect(self.MARGIN + x * self.cell_size, self.MARGIN + y * self.cell_size, self.cell_size, self.cell_size)
                rect_bot = pygame.Rect(self.WINDOW_WIDTH // 2 + self.MARGIN + x * self.cell_size, self.MARGIN + y * self.cell_size, self.cell_size, self.cell_size)
                
                if self.user_field.field[y][x] == 1:
                    pygame.draw.rect(self.screen, WHITE, rect_user)

                if self.user_field.field[y][x] == -1:
                    pygame.draw.rect(self.screen, RED, rect_user)

                if self.user_field.field[y][x] == -2:
                    pygame.draw.rect(self.screen, GREEN, rect_user)

                if self.user_field.field[y][x] == -3:
                    pygame.draw.rect(self.screen, GRAY, rect_user)

                if self.bot.field.field[y][x] == -1:
                    pygame.draw.rect(self.screen, RED, rect_bot)

                if self.bot.field.field[y][x] == -2:
                    pygame.draw.rect(self.screen, GREEN, rect_bot)

                if self.bot.field.field[y][x] == -3:
                    pygame.draw.rect(self.screen, GRAY, rect_bot)
                
                pygame.draw.rect(self.screen, GRAY, rect_user, 1)
                pygame.draw.rect(self.screen, GRAY, rect_bot, 1)

        pygame.display.flip()


    def update(self):
        if self.is_running:
            if not self.user_step:
                bot_step = self.bot.step()

                if self.user_field.alive == 0:
                    self.win = False

                if not bot_step: self.user_step = True
                

    def run(self):
        open = True
        clock = pygame.time.Clock()

        while open:
            if self.is_running:
                pygame.display.set_caption('ИГРА ИДЕТ')
            else:
                pygame.display.set_caption('ИГРА ПРИОСТАНОВЛЕНА')

            if self.win:
                pygame.display.set_caption('ПОБЕДА')
                self.is_running = False
            elif self.win == False:
                pygame.display.set_caption('ПОРАЖЕНИЕ')
                self.is_running = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    open = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and self.win is None:
                        if not self.correct:
                            self.correct = self.user_field.correct_ships()
                            if self.correct:
                                self.is_running = not self.is_running
                        else:
                            self.is_running = not self.is_running

                    if event.key == pygame.K_r:
                        self.restart()
                            
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_x, mouse_y = event.pos
                    if (self.MARGIN < mouse_x < self.WINDOW_WIDTH // 2 - self.MARGIN and
                        self.MARGIN < mouse_y < self.WINDOW_HEIGHT // 2 - self.MARGIN
                        and not self.is_running):

                        x = (mouse_x - self.MARGIN) // self.cell_size
                        y = (mouse_y - self.MARGIN) // self.cell_size

                        if self.user_field.field[y][x] == 0:
                            self.user_field.field[y][x] = 1
                        else:
                            self.user_field.field[y][x] = 0

                    if (self.MARGIN + self.WINDOW_WIDTH // 2 < mouse_x < self.WINDOW_WIDTH - self.MARGIN and
                        self.MARGIN + self.WINDOW_HEIGHT // 2 < self.WINDOW_HEIGHT - self.MARGIN and self.is_running):

                        x = ((mouse_x - (self.MARGIN * 2 + (self.WINDOW_WIDTH // 2) )) // self.cell_size) + 1
                        y = (mouse_y - self.MARGIN) // self.cell_size

                        if (x, y) not in self.bot_explored_cells:
                            shot = self.bot.field.shot(x, y)
                            self.bot_explored_cells.append((x, y))

                            if shot == -1:
                                self.user_step = False

                        if self.bot.field.alive == 0:
                            self.win = True

            self.draw()
            self.update()
            clock.tick(60)

        pygame.quit()


if __name__ == '__main__':
    game = Game()
    game.run()