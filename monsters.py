import random
import pygame
from constants import (
    SLIME_HP, SLIME_ATK, SLIME_DEF, SLIME_EXP, SLIME_GOLD,
    SKELETON_HP, SKELETON_ATK, SKELETON_DEF, SKELETON_EXP, SKELETON_GOLD,
    CHEST_MONSTER_HP, CHEST_MONSTER_ATK, CHEST_MONSTER_DEF, CHEST_MONSTER_EXP, CHEST_MONSTER_GOLD,
    TILE_SIZE, GREEN, WHITE, GRAY, BROWN, RED, DARK_GRAY
)
from font_utils import get_font
from character import Character
from items import Gold, HealthPotion, generate_random_equipment


class Monster(Character):
    def __init__(self, name, hp, atk, def_, speed, exp_reward, gold_range, x=0, y=0):
        super().__init__(name, hp, atk, def_, speed, x, y)
        self.exp_reward = exp_reward
        self.gold_range = gold_range
        self.color = RED
        self.drops = []
        self.generate_drops()

    def generate_drops(self):
        self.drops = []
        gold_amount = random.randint(self.gold_range[0], self.gold_range[1])
        self.drops.append(Gold(gold_amount))
        
        if random.random() < 0.3:
            potion = HealthPotion(random.choice([20, 30, 40]))
            self.drops.append(potion)
        
        if random.random() < 0.15:
            equipment = generate_random_equipment()
            self.drops.append(equipment)

    def get_drops(self):
        return self.drops

    def draw(self, screen, offset_x, offset_y):
        rect = self.get_rect(offset_x, offset_y)
        pygame.draw.rect(screen, self.color, rect)
        pygame.draw.rect(screen, WHITE, rect, 2)
        
        center_x = rect.centerx
        center_y = rect.centery
        
        font = get_font(14)
        text = font.render(self.get_icon(), True, WHITE)
        text_rect = text.get_rect(center=(center_x, center_y))
        screen.blit(text, text_rect)

    def get_icon(self):
        return "怪"

    def draw_health_bar(self, screen, offset_x, offset_y):
        rect = self.get_rect(offset_x, offset_y)
        bar_width = TILE_SIZE - 4
        bar_height = 6
        bar_x = rect.x + 2
        bar_y = rect.y - 8
        
        pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        
        max_hp = self.get_total_hp()
        if max_hp <= 0:
            return
            
        hp_ratio = self.current_hp / max_hp
        fill_width = int(bar_width * hp_ratio)
        
        pygame.draw.rect(screen, RED, (bar_x, bar_y, fill_width, bar_height))


class Slime(Monster):
    def __init__(self, x=0, y=0):
        super().__init__(
            name="史莱姆",
            hp=SLIME_HP,
            atk=SLIME_ATK,
            def_=SLIME_DEF,
            speed=1,
            exp_reward=SLIME_EXP,
            gold_range=SLIME_GOLD,
            x=x, y=y
        )
        self.color = GREEN

    def get_icon(self):
        return "史"


class Skeleton(Monster):
    def __init__(self, x=0, y=0):
        super().__init__(
            name="骷髅",
            hp=SKELETON_HP,
            atk=SKELETON_ATK,
            def_=SKELETON_DEF,
            speed=2,
            exp_reward=SKELETON_EXP,
            gold_range=SKELETON_GOLD,
            x=x, y=y
        )
        self.color = GRAY

    def get_icon(self):
        return "骷"


class ChestMonster(Monster):
    def __init__(self, x=0, y=0):
        super().__init__(
            name="宝箱怪",
            hp=CHEST_MONSTER_HP,
            atk=CHEST_MONSTER_ATK,
            def_=CHEST_MONSTER_DEF,
            speed=1,
            exp_reward=CHEST_MONSTER_EXP,
            gold_range=CHEST_MONSTER_GOLD,
            x=x, y=y
        )
        self.color = BROWN
        self.is_disguised = True

    def generate_drops(self):
        self.drops = []
        gold_amount = random.randint(self.gold_range[0], self.gold_range[1])
        self.drops.append(Gold(gold_amount))
        
        if random.random() < 0.5:
            potion = HealthPotion(random.choice([30, 50, 80]))
            self.drops.append(potion)
        
        if random.random() < 0.4:
            equipment = generate_random_equipment()
            self.drops.append(equipment)

    def reveal(self):
        self.is_disguised = False

    def draw(self, screen, offset_x, offset_y):
        rect = self.get_rect(offset_x, offset_y)
        
        if self.is_disguised:
            pygame.draw.rect(screen, BROWN, rect)
            pygame.draw.rect(screen, GRAY, rect, 2)
            
            center_x = rect.centerx
            center_y = rect.centery
            
            font = get_font(14)
            text = font.render("箱", True, WHITE)
            text_rect = text.get_rect(center=(center_x, center_y))
            screen.blit(text, text_rect)
        else:
            super().draw(screen, offset_x, offset_y)

    def get_icon(self):
        return "怪"


def generate_monsters_in_room(room, min_monsters=1, max_monsters=3):
    monsters = []
    num_monsters = random.randint(min_monsters, max_monsters)
    
    monster_types = [Slime, Skeleton, ChestMonster]
    weights = [0.5, 0.35, 0.15]
    
    for _ in range(num_monsters):
        monster_class = random.choices(monster_types, weights=weights, k=1)[0]
        
        while True:
            x = random.randint(room.x1 + 1, room.x2 - 1)
            y = random.randint(room.y1 + 1, room.y2 - 1)
            
            position_valid = True
            for monster in monsters:
                if monster.x == x and monster.y == y:
                    position_valid = False
                    break
            
            if position_valid:
                monster = monster_class(x=x, y=y)
                monsters.append(monster)
                break
    
    return monsters


def generate_chest_monsters_in_room(room, num_chests=1):
    chests = []
    for _ in range(num_chests):
        while True:
            x = random.randint(room.x1 + 1, room.x2 - 1)
            y = random.randint(room.y1 + 1, room.y2 - 1)
            
            position_valid = True
            for chest in chests:
                if chest.x == x and chest.y == y:
                    position_valid = False
                    break
            
            if position_valid:
                chest = ChestMonster(x=x, y=y)
                chests.append(chest)
                break
    
    return chests
