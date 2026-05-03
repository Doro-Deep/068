import random
import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, RED, GREEN, YELLOW, GRAY,
    RARITY_COLORS
)
from font_utils import get_font
from character import Player
from monsters import Monster, ChestMonster
from items import Gold, HealthPotion, Equipment


class CombatSystem:
    def __init__(self, player):
        self.player = player
        self.current_monster = None
        self.in_combat = False
        self.combat_log = []
        self.turn = "player"
        self.selected_action = None
        self.result = None

    def start_combat(self, monster):
        self.current_monster = monster
        self.in_combat = True
        self.combat_log = []
        self.turn = "player"
        self.result = None
        
        if isinstance(monster, ChestMonster):
            monster.reveal()
            self.add_log(f"发现宝箱怪！ {monster.name} 向你袭来！")
        else:
            self.add_log(f"遭遇了 {monster.name}！战斗开始！")
        
        self.add_log(f"你的生命: {self.player.current_hp}/{self.player.get_total_hp()}")
        self.add_log(f"敌人生命: {monster.current_hp}/{monster.get_total_hp()}")

    def add_log(self, message):
        self.combat_log.append(message)
        if len(self.combat_log) > 20:
            self.combat_log.pop(0)

    def calculate_damage(self, attacker, defender):
        base_damage = attacker.get_total_atk()
        defense = defender.get_total_def()
        
        variance = random.uniform(0.8, 1.2)
        damage = int(base_damage * variance)
        
        actual_damage = max(1, damage - defense)
        return actual_damage, base_damage, defense

    def player_attack(self):
        if not self.in_combat or self.turn != "player":
            return

        monster = self.current_monster
        actual_damage, base_damage, defense = self.calculate_damage(self.player, monster)
        
        monster.take_damage(actual_damage)
        
        self.add_log(f"你对 {monster.name} 发动攻击！")
        self.add_log(f"  基础攻击力: {base_damage} - 敌人防御: {defense} = 实际伤害: {actual_damage}")

        if not monster.is_alive():
            self.end_combat(player_won=True)
        else:
            self.add_log(f"敌人剩余生命: {monster.current_hp}/{monster.get_total_hp()}")
            self.turn = "monster"

    def player_use_potion(self, index=None):
        if not self.in_combat or self.turn != "player":
            return

        potion_index = None
        for i, item in enumerate(self.player.inventory):
            if isinstance(item, HealthPotion):
                potion_index = i
                break
        
        if potion_index is None:
            self.add_log("你没有药水！")
            return

        success, message = self.player.use_potion(potion_index)
        if success:
            self.add_log(message)
            self.add_log(f"当前生命: {self.player.current_hp}/{self.player.get_total_hp()}")
            self.turn = "monster"
        else:
            self.add_log(message)

    def player_escape(self):
        if not self.in_combat or self.turn != "player":
            return False

        escape_chance = 0.4 + (self.player.get_total_speed() - self.current_monster.get_total_speed()) * 0.05
        escape_chance = max(0.1, min(0.9, escape_chance))

        if random.random() < escape_chance:
            self.add_log("你成功逃跑了！")
            self.in_combat = False
            self.result = None
            return True
        else:
            self.add_log("逃跑失败！")
            self.turn = "monster"
            return False

    def monster_turn(self):
        if not self.in_combat or self.turn != "monster":
            return

        monster = self.current_monster
        actual_damage, base_damage, defense = self.calculate_damage(monster, self.player)
        
        self.player.take_damage(actual_damage)
        
        self.add_log(f"{monster.name} 向你发动攻击！")
        self.add_log(f"  基础攻击力: {base_damage} - 你的防御: {defense} = 实际伤害: {actual_damage}")

        if not self.player.is_alive():
            self.end_combat(player_won=False)
        else:
            self.add_log(f"你剩余生命: {self.player.current_hp}/{self.player.get_total_hp()}")
            self.turn = "player"

    def end_combat(self, player_won):
        self.in_combat = False
        self.result = player_won

        if player_won:
            monster = self.current_monster
            self.add_log(f"你击败了 {monster.name}！")
            
            exp_gained = monster.exp_reward
            levels_gained = self.player.add_exp(exp_gained)
            self.add_log(f"获得经验值: +{exp_gained}")
            
            if levels_gained > 0:
                self.add_log(f"升级！你升到了 Lv.{self.player.level}！")
                self.add_log("生命、攻击、防御均已提升！")
            
            self.player.kills += 1

            drops = monster.get_drops()
            for drop in drops:
                if isinstance(drop, Gold):
                    self.player.add_gold(drop.amount)
                    self.add_log(f"获得金币: +{drop.amount}")
                else:
                    if self.player.add_to_inventory(drop):
                        self.add_log(f"获得物品: {drop.name}")
                    else:
                        self.add_log(f"背包已满，无法拾取: {drop.name}")
        else:
            self.add_log("你被击败了...")
            self.add_log("游戏结束！")

    def process_combat_turn(self):
        if self.turn == "monster" and self.in_combat:
            self.monster_turn()

    def draw(self, screen):
        if not self.in_combat and not self.result:
            return

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 200), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        screen.blit(overlay, (0, 0))

        panel_x = SCREEN_WIDTH // 4
        panel_y = SCREEN_HEIGHT // 6
        panel_width = SCREEN_WIDTH // 2
        panel_height = SCREEN_HEIGHT * 2 // 3

        pygame.draw.rect(screen, (40, 40, 60), (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, WHITE, (panel_x, panel_y, panel_width, panel_height), 3)

        title_font = get_font(36)
        title = "战斗胜利！" if self.result == True else "战斗失败..." if self.result == False else "战斗中"
        title_color = GREEN if self.result == True else RED if self.result == False else YELLOW
        title_text = title_font.render(title, True, title_color)
        title_rect = title_text.get_rect(centerx=panel_x + panel_width // 2, y=panel_y + 20)
        screen.blit(title_text, title_rect)

        if self.current_monster:
            monster = self.current_monster
            monster_font = get_font(28)
            monster_text = monster_font.render(f"敌人: {monster.name}", True, RED)
            monster_hp_text = monster_font.render(
                f"生命: {monster.current_hp}/{monster.get_total_hp()}", 
                True, WHITE
            )
            screen.blit(monster_text, (panel_x + 20, panel_y + 70))
            screen.blit(monster_hp_text, (panel_x + 20, panel_y + 100))

        player_font = get_font(28)
        player_text = player_font.render(f"你 (Lv.{self.player.level})", True, YELLOW)
        player_hp_text = player_font.render(
            f"生命: {self.player.current_hp}/{self.player.get_total_hp()}", 
            True, WHITE
        )
        screen.blit(player_text, (panel_x + 20, panel_y + 140))
        screen.blit(player_hp_text, (panel_x + 20, panel_y + 170))

        log_font = get_font(22)
        log_y = panel_y + 210
        log_rect_height = panel_height - 280

        pygame.draw.rect(screen, (30, 30, 50), (panel_x + 20, log_y, panel_width - 40, log_rect_height))
        pygame.draw.rect(screen, GRAY, (panel_x + 20, log_y, panel_width - 40, log_rect_height), 1)

        for i, log_message in enumerate(self.combat_log[-8:]):
            log_text = log_font.render(log_message, True, WHITE)
            screen.blit(log_text, (panel_x + 30, log_y + 10 + i * 25))

        if self.in_combat and self.turn == "player":
            button_font = get_font(24)
            
            attack_button = pygame.Rect(panel_x + 30, panel_y + panel_height - 60, 110, 40)
            potion_button = pygame.Rect(panel_x + panel_width // 2 - 55, panel_y + panel_height - 60, 110, 40)
            escape_button = pygame.Rect(panel_x + panel_width - 140, panel_y + panel_height - 60, 110, 40)
            
            pygame.draw.rect(screen, (60, 60, 100), attack_button)
            pygame.draw.rect(screen, WHITE, attack_button, 2)
            attack_text = button_font.render("攻击 [A]", True, WHITE)
            attack_rect = attack_text.get_rect(center=attack_button.center)
            screen.blit(attack_text, attack_rect)

            pygame.draw.rect(screen, (60, 100, 60), potion_button)
            pygame.draw.rect(screen, WHITE, potion_button, 2)
            potion_text = button_font.render("用药 [P]", True, WHITE)
            potion_rect = potion_text.get_rect(center=potion_button.center)
            screen.blit(potion_text, potion_rect)

            pygame.draw.rect(screen, (100, 80, 60), escape_button)
            pygame.draw.rect(screen, WHITE, escape_button, 2)
            escape_text = button_font.render("逃跑 [E]", True, WHITE)
            escape_rect = escape_text.get_rect(center=escape_button.center)
            screen.blit(escape_text, escape_rect)

        elif self.result is not None:
            button_font = get_font(28)
            continue_button = pygame.Rect(panel_x + panel_width // 2 - 70, panel_y + panel_height - 60, 140, 40)
            
            pygame.draw.rect(screen, (60, 60, 100), continue_button)
            pygame.draw.rect(screen, WHITE, continue_button, 2)
            continue_text = button_font.render("继续 [Space]", True, WHITE)
            continue_rect = continue_text.get_rect(center=continue_button.center)
            screen.blit(continue_text, continue_rect)


class GameOverScreen:
    def __init__(self, player):
        self.player = player
        self.visible = False

    def show(self):
        self.visible = True

    def draw(self, screen):
        if not self.visible:
            return

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 230), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        screen.blit(overlay, (0, 0))

        title_font = get_font(64)
        title_text = title_font.render("游戏结束", True, RED)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        screen.blit(title_text, title_rect)

        stats_font = get_font(32)
        stats = [
            f"等级: Lv.{self.player.level}",
            f"击杀数: {self.player.kills}",
            f"获得金币: {self.player.gold}",
        ]

        for i, stat in enumerate(stats):
            stat_text = stats_font.render(stat, True, WHITE)
            stat_rect = stat_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + i * 40))
            screen.blit(stat_text, stat_rect)

        restart_font = get_font(28)
        restart_text = restart_font.render("按 R 重新开始", True, YELLOW)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        screen.blit(restart_text, restart_rect)
