import random
import pygame
from constants import (
    MAP_WIDTH, MAP_HEIGHT, TILE_SIZE, ROOM_MIN_SIZE, ROOM_MAX_SIZE,
    MIN_ROOMS, MAX_ROOMS, BLACK, BROWN, DARK_GRAY
)


class Room:
    def __init__(self, x, y, w, h):
        self.x1 = x
        self.y1 = y
        self.x2 = x + w
        self.y2 = y + h
        self.width = w
        self.height = h
        self.visited = False

    def center(self):
        center_x = (self.x1 + self.x2) // 2
        center_y = (self.y1 + self.y2) // 2
        return center_x, center_y

    def intersects(self, other):
        return (self.x1 <= other.x2 + 1 and self.x2 >= other.x1 - 1 and
                self.y1 <= other.y2 + 1 and self.y2 >= other.y1 - 1)

    def get_random_position(self):
        x = random.randint(self.x1 + 1, self.x2 - 1)
        y = random.randint(self.y1 + 1, self.y2 - 1)
        return x, y


class Dungeon:
    def __init__(self, width=MAP_WIDTH, height=MAP_HEIGHT):
        self.width = width
        self.height = height
        self.tiles = self.initialize_tiles()
        self.rooms = []
        self.explored = set()
        self.generated = False

    def initialize_tiles(self):
        return [[True for _ in range(self.height)] for _ in range(self.width)]

    def generate(self):
        self.tiles = self.initialize_tiles()
        self.rooms = []
        self.explored = set()
        
        num_rooms = random.randint(MIN_ROOMS, MAX_ROOMS)
        
        for _ in range(num_rooms * 3):
            w = random.randint(ROOM_MIN_SIZE, ROOM_MAX_SIZE)
            h = random.randint(ROOM_MIN_SIZE, ROOM_MAX_SIZE)
            x = random.randint(1, self.width - w - 1)
            y = random.randint(1, self.height - h - 1)
            
            new_room = Room(x, y, w, h)
            
            failed = False
            for other_room in self.rooms:
                if new_room.intersects(other_room):
                    failed = True
                    break
            
            if not failed:
                self.create_room(new_room)
                self.rooms.append(new_room)
                
                if len(self.rooms) > 1:
                    prev_x, prev_y = self.rooms[-2].center()
                    curr_x, curr_y = new_room.center()
                    
                    if random.randint(0, 1) == 1:
                        self.create_h_tunnel(prev_x, curr_x, prev_y)
                        self.create_v_tunnel(prev_y, curr_y, curr_x)
                    else:
                        self.create_v_tunnel(prev_y, curr_y, prev_x)
                        self.create_h_tunnel(prev_x, curr_x, curr_y)
            
            if len(self.rooms) >= num_rooms:
                break
        
        self.generated = True
        return self.rooms

    def create_room(self, room):
        for x in range(room.x1 + 1, room.x2):
            for y in range(room.y1 + 1, room.y2):
                if 0 <= x < self.width and 0 <= y < self.height:
                    self.tiles[x][y] = False

    def create_h_tunnel(self, x1, x2, y):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= x < self.width and 0 <= y < self.height:
                self.tiles[x][y] = False
            if 0 <= x < self.width and 0 <= y - 1 < self.height:
                self.tiles[x][y - 1] = False

    def create_v_tunnel(self, y1, y2, x):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= x < self.width and 0 <= y < self.height:
                self.tiles[x][y] = False
            if 0 <= x - 1 < self.width and 0 <= y < self.height:
                self.tiles[x - 1][y] = False

    def is_walkable(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return not self.tiles[x][y]
        return False

    def is_in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def get_starting_position(self):
        if self.rooms:
            return self.rooms[0].center()
        return self.width // 2, self.height // 2

    def explore_area(self, x, y, radius=5):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius:
                    nx, ny = x + dx, y + dy
                    if self.is_in_bounds(nx, ny):
                        self.explored.add((nx, ny))

    def is_explored(self, x, y):
        return (x, y) in self.explored

    def draw(self, screen, offset_x, offset_y):
        viewport_width = screen.get_width() // TILE_SIZE
        viewport_height = screen.get_height() // TILE_SIZE
        
        for x in range(viewport_width + 1):
            for y in range(viewport_height + 1):
                map_x = offset_x + x
                map_y = offset_y + y
                
                if 0 <= map_x < self.width and 0 <= map_y < self.height:
                    screen_x = x * TILE_SIZE
                    screen_y = y * TILE_SIZE
                    
                    if self.tiles[map_x][map_y]:
                        pygame.draw.rect(screen, DARK_GRAY, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                        pygame.draw.rect(screen, BLACK, (screen_x + 2, screen_y + 2, TILE_SIZE - 4, TILE_SIZE - 4))
                    else:
                        pygame.draw.rect(screen, BROWN, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                        pygame.draw.rect(screen, (100, 80, 60), (screen_x + 1, screen_y + 1, TILE_SIZE - 2, TILE_SIZE - 2))
