import random
import pygame
from constants import (
    PLAYER_BASE_HP, PLAYER_BASE_ATK, PLAYER_BASE_DEF, PLAYER_BASE_SPEED,
    PLAYER_EXP_TO_LEVEL, PLAYER_EXP_MULTIPLIER,
    TILE_SIZE, WHITE, BLACK, YELLOW, GREEN, RED, BLUE, GRAY, DARK_GRAY
)
from font_utils import get_font
from items import Equipment, HealthPotion, WEAPON_SLOT, ARMOR_SLOT, ACCESSORY_SLOT


class Character:
    def __init__(self, name, hp, atk, def_, speed, x=0, y=0):
        self.name = name
        self.base_hp = hp
        self.current_hp = hp
        self.base_atk = atk
        self.base_def = def_
        self.base_speed = speed
        self.x = x
        self.y = y
        self.alive = True

    def get_total_hp(self):
        return self.base_hp

    def get_total_atk(self):
        return self.base_atk

    def get_total_def(self):
        return self.base_def

    def get_total_speed(self):
        return self.base_speed

    def take_damage(self, damage):
        actual_damage = max(1, damage - self.get_total_def())
        self.current_hp -= actual_damage
        if self.current_hp <= 0:
            self.current_hp = 0
            self.alive = False
        return actual_damage

    def heal(self, amount):
        self.current_hp = min(self.get_total_hp(), self.current_hp + amount)
        return amount

    def is_alive(self):
        return self.alive

    def move(self, dx, dy, dungeon):
        new_x = self.x + dx
        new_y = self.y + dy
        if dungeon.is_walkable(new_x, new_y):
            self.x = new_x
            self.y = new_y
            return True
        return False

    def get_rect(self, offset_x=0, offset_y=0):
        screen_x = (self.x - offset_x) * TILE_SIZE
        screen_y = (self.y - offset_y) * TILE_SIZE
        return pygame.Rect(screen_x, screen_y, TILE_SIZE, TILE_SIZE)


class Player(Character):
    def __init__(self, name="勇者", x=0, y=0):
        super().__init__(
            name=name,
            hp=PLAYER_BASE_HP,
            atk=PLAYER_BASE_ATK,
            def_=PLAYER_BASE_DEF,
            speed=PLAYER_BASE_SPEED,
            x=x, y=y
        )
        self.level = 1
        self.exp = 0
        self.exp_to_next = PLAYER_EXP_TO_LEVEL
        self.gold = 0
        self.kills = 0
        
        self.equipment = {
            WEAPON_SLOT: None,
            ARMOR_SLOT: None,
            ACCESSORY_SLOT: None
        }
        
        self.inventory = []
        self.max_inventory = 20

    def get_total_hp(self):
        bonus = 0
        for slot, item in self.equipment.items():
            if item and isinstance(item, Equipment):
                bonus += item.hp_bonus
        return self.base_hp + bonus

    def get_total_atk(self):
        bonus = 0
        for slot, item in self.equipment.items():
            if item and isinstance(item, Equipment):
                bonus += item.atk_bonus
        return self.base_atk + bonus

    def get_total_def(self):
        bonus = 0
        for slot, item in self.equipment.items():
            if item and isinstance(item, Equipment):
                bonus += item.def_bonus
        return self.base_def + bonus

    def get_total_speed(self):
        bonus = 0
        for slot, item in self.equipment.items():
            if item and isinstance(item, Equipment):
                bonus += item.speed_bonus
        return self.base_speed + bonus

    def add_exp(self, amount):
        self.exp += amount
        levels_gained = 0
        while self.exp >= self.exp_to_next:
            self.exp -= self.exp_to_next
            self.level += 1
            self.exp_to_next = int(self.exp_to_next * PLAYER_EXP_MULTIPLIER)
            self.base_hp += 20
            self.base_atk += 3
            self.base_def += 2
            self.current_hp = self.get_total_hp()
            levels_gained += 1
        return levels_gained

    def add_gold(self, amount):
        self.gold += amount
        return amount

    def equip(self, item):
        if not isinstance(item, Equipment):
            return False, "该物品无法装备"
        
        slot = item.slot
        old_item = self.equipment[slot]
        self.equipment[slot] = item
        
        if old_item:
            if len(self.inventory) < self.max_inventory:
                self.inventory.append(old_item)
            else:
                return False, "背包已满，无法装备"
        
        if item in self.inventory:
            self.inventory.remove(item)
        
        return True, f"已装备: {item.name}"

    def add_to_inventory(self, item):
        if len(self.inventory) >= self.max_inventory:
            return False
        self.inventory.append(item)
        return True

    def use_potion(self, index):
        if 0 <= index < len(self.inventory):
            item = self.inventory[index]
            if isinstance(item, HealthPotion):
                healed = self.heal(item.heal_amount)
                self.inventory.pop(index)
                return True, f"使用 {item.name}，恢复 {healed} 生命值"
        return False, "无法使用该物品"

    def draw(self, screen, offset_x, offset_y):
        rect = self.get_rect(offset_x, offset_y)
        pygame.draw.rect(screen, YELLOW, rect)
        pygame.draw.rect(screen, WHITE, rect, 2)
        
        center_x = rect.centerx
        center_y = rect.centery
        
        pygame.draw.circle(screen, YELLOW, (center_x, center_y - 5), 10)
        pygame.draw.rect(screen, YELLOW, (center_x - 6, center_y + 2, 12, 12))
        
        font = get_font(14)
        text = font.render("勇", True, BLACK)
        text_rect = text.get_rect(center=(center_x, center_y))
        screen.blit(text, text_rect)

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
        
        if hp_ratio > 0.5:
            color = GREEN
        elif hp_ratio > 0.25:
            color = YELLOW
        else:
            color = RED
        
        pygame.draw.rect(screen, color, (bar_x, bar_y, fill_width, bar_height))
