import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, RED, GREEN, YELLOW,
    GRAY, DARK_GRAY, GOLD, PURPLE, RARITY_COLORS, RARITY_NAMES
)
from items import Equipment, HealthPotion, Gold, WEAPON_SLOT, ARMOR_SLOT, ACCESSORY_SLOT


class HUD:
    def __init__(self, player):
        self.player = player
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_large = pygame.font.Font(None, 32)

    def draw(self, screen):
        self._draw_health_bar(screen)
        self._draw_exp_bar(screen)
        self._draw_stats(screen)
        self._draw_controls_hint(screen)

    def _draw_health_bar(self, screen):
        bar_x = 20
        bar_y = 20
        bar_width = 200
        bar_height = 25

        player = self.player
        current_hp = player.current_hp
        max_hp = player.get_total_hp()
        
        if max_hp <= 0:
            return
            
        hp_ratio = current_hp / max_hp

        pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        
        fill_width = int(bar_width * hp_ratio)
        if hp_ratio > 0.5:
            color = GREEN
        elif hp_ratio > 0.25:
            color = YELLOW
        else:
            color = RED
        
        pygame.draw.rect(screen, color, (bar_x, bar_y, fill_width, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)

        hp_text = self.font_medium.render(f"HP: {current_hp}/{max_hp}", True, WHITE)
        hp_rect = hp_text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2))
        screen.blit(hp_text, hp_rect)

    def _draw_exp_bar(self, screen):
        bar_x = 20
        bar_y = 55
        bar_width = 200
        bar_height = 15

        player = self.player
        current_exp = player.exp
        exp_to_next = player.exp_to_next
        
        if exp_to_next <= 0:
            exp_to_next = 1
            current_exp = 0
            
        exp_ratio = current_exp / exp_to_next

        pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        
        fill_width = int(bar_width * exp_ratio)
        pygame.draw.rect(screen, PURPLE, (bar_x, bar_y, fill_width, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)

        exp_text = self.font_small.render(f"Lv.{player.level}  EXP: {current_exp}/{exp_to_next}", True, WHITE)
        exp_rect = exp_text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2))
        screen.blit(exp_text, exp_rect)

    def _draw_stats(self, screen):
        player = self.player
        stats_x = SCREEN_WIDTH - 150
        stats_y = 20

        stats = [
            f"等级: Lv.{player.level}",
            f"攻击: {player.get_total_atk()}",
            f"防御: {player.get_total_def()}",
            f"速度: {player.get_total_speed()}",
            f"金币: {player.gold}",
            f"击杀: {player.kills}",
        ]

        for i, stat in enumerate(stats):
            stat_text = self.font_small.render(stat, True, WHITE)
            screen.blit(stat_text, (stats_x, stats_y + i * 18))

    def _draw_controls_hint(self, screen):
        hints = [
            "方向键/WASD: 移动",
            "I: 背包/装备",
            "A: 攻击(战斗中)",
            "P: 使用药水(战斗中)",
            "H: 帮助",
        ]
        
        hint_y = SCREEN_HEIGHT - 120
        for i, hint in enumerate(hints):
            hint_text = self.font_small.render(hint, True, GRAY)
            screen.blit(hint_text, (20, hint_y + i * 18))


class InventoryUI:
    def __init__(self, player):
        self.player = player
        self.visible = False
        self.selected_item = None
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_large = pygame.font.Font(None, 32)

    def toggle(self):
        self.visible = not self.visible
        self.selected_item = None

    def handle_event(self, event):
        if not self.visible:
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_i or event.key == pygame.K_ESCAPE:
                self.toggle()

    def draw(self, screen):
        if not self.visible:
            return

        panel_x = SCREEN_WIDTH // 6
        panel_y = SCREEN_HEIGHT // 8
        panel_width = SCREEN_WIDTH * 2 // 3
        panel_height = SCREEN_HEIGHT * 3 // 4

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 180), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        screen.blit(overlay, (0, 0))

        pygame.draw.rect(screen, (40, 40, 60), (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, WHITE, (panel_x, panel_y, panel_width, panel_height), 3)

        title_text = self.font_large.render("背包 & 装备", True, YELLOW)
        title_rect = title_text.get_rect(centerx=panel_x + panel_width // 2, y=panel_y + 15)
        screen.blit(title_text, title_rect)

        equip_section_y = panel_y + 60
        equip_text = self.font_medium.render("装备栏", True, WHITE)
        screen.blit(equip_text, (panel_x + 30, equip_section_y))

        equip_slots = [
            (WEAPON_SLOT, "武器", panel_x + 30, equip_section_y + 35),
            (ARMOR_SLOT, "护甲", panel_x + 150, equip_section_y + 35),
            (ACCESSORY_SLOT, "饰品", panel_x + 270, equip_section_y + 35),
        ]

        for slot, name, slot_x, slot_y in equip_slots:
            slot_rect = pygame.Rect(slot_x, slot_y, 100, 80)
            pygame.draw.rect(screen, DARK_GRAY, slot_rect)
            pygame.draw.rect(screen, GRAY, slot_rect, 2)

            slot_name = self.font_small.render(name, True, WHITE)
            slot_name_rect = slot_name.get_rect(centerx=slot_rect.centerx, y=slot_y + 5)
            screen.blit(slot_name, slot_name_rect)

            item = self.player.equipment.get(slot)
            if item:
                rarity_color = RARITY_COLORS.get(item.rarity, GRAY)
                pygame.draw.rect(screen, rarity_color, (slot_x + 2, slot_y + 2, 96, 76), 2)
                
                item_name = self.font_small.render(item.name, True, rarity_color)
                item_name_rect = item_name.get_rect(centerx=slot_rect.centerx, y=slot_y + 30)
                screen.blit(item_name, item_name_rect)

                bonus_text = self.font_small.render(item.get_bonus_str()[:15], True, GRAY)
                bonus_rect = bonus_text.get_rect(centerx=slot_rect.centerx, y=slot_y + 50)
                screen.blit(bonus_text, bonus_rect)

        inv_section_y = equip_section_y + 130
        inv_text = self.font_medium.render(f"背包 ({len(self.player.inventory)}/{self.player.max_inventory})", True, WHITE)
        screen.blit(inv_text, (panel_x + 30, inv_section_y))

        inv_start_x = panel_x + 30
        inv_start_y = inv_section_y + 35
        slot_size = 70
        slots_per_row = 5

        for i, item in enumerate(self.player.inventory):
            row = i // slots_per_row
            col = i % slots_per_row
            slot_x = inv_start_x + col * (slot_size + 10)
            slot_y = inv_start_y + row * (slot_size + 10)

            if slot_y + slot_size > panel_y + panel_height - 50:
                break

            slot_rect = pygame.Rect(slot_x, slot_y, slot_size, slot_size)
            
            if isinstance(item, Equipment):
                rarity_color = RARITY_COLORS.get(item.rarity, GRAY)
                pygame.draw.rect(screen, (50, 50, 70), slot_rect)
                pygame.draw.rect(screen, rarity_color, slot_rect, 2)
                
                item_name = self.font_small.render(item.name, True, rarity_color)
                item_name_rect = item_name.get_rect(centerx=slot_rect.centerx, y=slot_y + 10)
                screen.blit(item_name, item_name_rect)

                bonus = item.get_bonus_str()[:12]
                bonus_text = self.font_small.render(bonus, True, GRAY)
                bonus_rect = bonus_text.get_rect(centerx=slot_rect.centerx, y=slot_y + 30)
                screen.blit(bonus_text, bonus_rect)

                slot_num = self.font_small.render(f"[{i+1}E]", True, YELLOW)
                slot_num_rect = slot_num.get_rect(centerx=slot_rect.centerx, y=slot_y + 50)
                screen.blit(slot_num, slot_num_rect)

            elif isinstance(item, HealthPotion):
                pygame.draw.rect(screen, (60, 100, 60), slot_rect)
                pygame.draw.rect(screen, GREEN, slot_rect, 2)

                item_name = self.font_small.render("生命药水", True, GREEN)
                item_name_rect = item_name.get_rect(centerx=slot_rect.centerx, y=slot_y + 10)
                screen.blit(item_name, item_name_rect)

                heal_text = self.font_small.render(f"+{item.heal_amount}HP", True, WHITE)
                heal_rect = heal_text.get_rect(centerx=slot_rect.centerx, y=slot_y + 30)
                screen.blit(heal_text, heal_rect)

                slot_num = self.font_small.render(f"[{i+1}U]", True, YELLOW)
                slot_num_rect = slot_num.get_rect(centerx=slot_rect.centerx, y=slot_y + 50)
                screen.blit(slot_num, slot_num_rect)

        close_text = self.font_medium.render("按 I 或 ESC 关闭", True, GRAY)
        close_rect = close_text.get_rect(centerx=panel_x + panel_width // 2, y=panel_y + panel_height - 35)
        screen.blit(close_text, close_rect)

        equip_hint = self.font_small.render("数字键+E: 装备对应物品  数字键+U: 使用物品", True, GRAY)
        equip_hint_rect = equip_hint.get_rect(centerx=panel_x + panel_width // 2, y=panel_y + panel_height - 55)
        screen.blit(equip_hint, equip_hint_rect)


class HelpUI:
    def __init__(self):
        self.visible = False
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_large = pygame.font.Font(None, 36)

    def toggle(self):
        self.visible = not self.visible

    def handle_event(self, event):
        if not self.visible:
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_h or event.key == pygame.K_ESCAPE:
                self.toggle()

    def draw(self, screen):
        if not self.visible:
            return

        panel_x = SCREEN_WIDTH // 5
        panel_y = SCREEN_HEIGHT // 8
        panel_width = SCREEN_WIDTH * 3 // 5
        panel_height = SCREEN_HEIGHT * 3 // 4

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 200), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        screen.blit(overlay, (0, 0))

        pygame.draw.rect(screen, (40, 40, 60), (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, WHITE, (panel_x, panel_y, panel_width, panel_height), 3)

        title_text = self.font_large.render("游戏帮助", True, YELLOW)
        title_rect = title_text.get_rect(centerx=panel_x + panel_width // 2, y=panel_y + 20)
        screen.blit(title_text, title_rect)

        help_content = [
            ("游戏目标", "探索地牢，击败怪物，收集金币和装备，不断变强！"),
            ("", ""),
            ("操作说明", ""),
            ("  移动", "方向键 或 WASD"),
            ("  背包/装备", "按 I 键"),
            ("  使用药水", "在背包中按数字键+U，或战斗中按 P"),
            ("  装备物品", "在背包中按数字键+E"),
            ("  帮助", "按 H 键"),
            ("", ""),
            ("战斗系统", ""),
            ("  攻击", "按 A 键"),
            ("  使用药水", "按 P 键"),
            ("  继续", "战斗结束后按 空格"),
            ("", ""),
            ("怪物类型", ""),
            ("  史莱姆", "绿色，基础怪物，较弱"),
            ("  骷髅", "灰色，速度较快"),
            ("  宝箱怪", "棕色，伪装成宝箱，掉落丰厚"),
            ("", ""),
            ("装备稀有度", "普通(灰) < 优秀(绿) < 稀有(蓝) < 史诗(紫)"),
        ]

        text_y = panel_y + 70
        for section, content in help_content:
            if section:
                section_text = self.font_medium.render(section + ":", True, YELLOW)
                screen.blit(section_text, (panel_x + 40, text_y))
                
                if content:
                    content_text = self.font_small.render(content, True, WHITE)
                    screen.blit(content_text, (panel_x + 160, text_y + 5))
            else:
                text_y += 5
            text_y += 28

        close_text = self.font_medium.render("按 H 或 ESC 关闭", True, GRAY)
        close_rect = close_text.get_rect(centerx=panel_x + panel_width // 2, y=panel_y + panel_height - 40)
        screen.blit(close_text, close_rect)
