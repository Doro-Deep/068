import pygame
import sys
import random
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WHITE, BLACK, TILE_SIZE
)
from font_utils import get_font
from character import Player
from dungeon import Dungeon
from monsters import generate_monsters_in_room, Monster, ChestMonster
from combat import CombatSystem, GameOverScreen
from ui import HUD, InventoryUI, HelpUI
from items import Equipment, HealthPotion, WEAPON_SLOT, ARMOR_SLOT, ACCESSORY_SLOT


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("迷你地牢勇者")
        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False

        self.font_small = get_font(20)
        self.font_medium = get_font(28)
        self.font_large = get_font(48)

        self.new_game()

    def new_game(self):
        self.dungeon = Dungeon()
        self.dungeon.generate()

        start_x, start_y = self.dungeon.get_starting_position()
        self.player = Player(name="勇者", x=start_x, y=start_y)

        self.monsters = []
        for room in self.dungeon.rooms[1:]:
            room_monsters = generate_monsters_in_room(room, min_monsters=1, max_monsters=3)
            self.monsters.extend(room_monsters)

        self.camera_x = max(0, self.player.x - SCREEN_WIDTH // (2 * TILE_SIZE))
        self.camera_y = max(0, self.player.y - SCREEN_HEIGHT // (2 * TILE_SIZE))

        self.combat = CombatSystem(self.player)
        self.game_over = GameOverScreen(self.player)
        self.hud = HUD(self.player)
        self.inventory_ui = InventoryUI(self.player)
        self.help_ui = HelpUI()

        self.message = "欢迎来到地牢！使用方向键或WASD移动，按H查看帮助。"
        self.message_timer = 0

        self.pending_equip = None

    def show_message(self, text, duration=180):
        self.message = text
        self.message_timer = duration

    def update_camera(self):
        target_x = self.player.x - SCREEN_WIDTH // (2 * TILE_SIZE)
        target_y = self.player.y - SCREEN_HEIGHT // (2 * TILE_SIZE)

        max_camera_x = self.dungeon.width - SCREEN_WIDTH // TILE_SIZE
        max_camera_y = self.dungeon.height - SCREEN_HEIGHT // TILE_SIZE

        target_x = max(0, min(target_x, max_camera_x))
        target_y = max(0, min(target_y, max_camera_y))

        self.camera_x += (target_x - self.camera_x) * 0.1
        self.camera_y += (target_y - self.camera_y) * 0.1

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.game_over.visible:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.new_game()
                continue

            self.inventory_ui.handle_event(event)
            self.help_ui.handle_event(event)

            if event.type == pygame.KEYDOWN:
                if self.combat.in_combat:
                    self.handle_combat_input(event)
                elif not self.inventory_ui.visible and not self.help_ui.visible:
                    self.handle_movement_input(event)

                    if event.key == pygame.K_i:
                        self.inventory_ui.toggle()
                    elif event.key == pygame.K_h:
                        self.help_ui.toggle()
                    elif self.pending_equip is not None:
                        self.handle_equip_input(event)
                    else:
                        self.check_inventory_shortcuts(event)

    def handle_combat_input(self, event):
        if event.key == pygame.K_a or event.key == pygame.K_e or event.key == pygame.K_p:
            if self.combat.turn != "player" or not self.combat.in_combat:
                return

        if event.key == pygame.K_a:
            self.combat.player_attack()
        elif event.key == pygame.K_e:
            escaped = self.combat.player_escape()
            if escaped:
                self.show_message("成功逃离了战斗！")
        elif event.key == pygame.K_p:
            self.combat.player_use_potion()
        elif event.key == pygame.K_i:
            self.inventory_ui.toggle()
        elif event.key == pygame.K_h:
            self.help_ui.toggle()
        elif event.key == pygame.K_SPACE and self.combat.result is not None:
            if self.combat.result == False:
                self.game_over.show()
            else:
                if self.combat.current_monster is not None:
                    try:
                        self.monsters.remove(self.combat.current_monster)
                    except ValueError:
                        pass
                self.combat = CombatSystem(self.player)
                self.show_message("战斗胜利！继续探索吧。")

    def handle_movement_input(self, event):
        dx, dy = 0, 0

        if event.key in [pygame.K_UP, pygame.K_w]:
            dy = -1
        elif event.key in [pygame.K_DOWN, pygame.K_s]:
            dy = 1
        elif event.key in [pygame.K_LEFT, pygame.K_a]:
            dx = -1
        elif event.key in [pygame.K_RIGHT, pygame.K_d]:
            dx = 1

        if dx != 0 or dy != 0:
            new_x = self.player.x + dx
            new_y = self.player.y + dy

            for monster in self.monsters:
                if monster.x == new_x and monster.y == new_y:
                    self.combat.start_combat(monster)
                    return

            if self.dungeon.is_walkable(new_x, new_y):
                self.player.x = new_x
                self.player.y = new_y
                self.dungeon.explore_area(new_x, new_y, radius=4)

    def check_inventory_shortcuts(self, event):
        if pygame.K_1 <= event.key <= pygame.K_9:
            index = event.key - pygame.K_1
            if 0 <= index < len(self.player.inventory):
                self.pending_equip = index
                item = self.player.inventory[index]
                item_type = "装备" if isinstance(item, Equipment) else "物品"
                self.show_message(f"已选择第{index+1}个{item_type}，按E装备或U使用")

    def handle_equip_input(self, event):
        if self.pending_equip is not None:
            index = self.pending_equip
            if 0 <= index < len(self.player.inventory):
                item = self.player.inventory[index]

                if event.key == pygame.K_e and isinstance(item, Equipment):
                    success, message = self.player.equip(item)
                    self.show_message(message)
                elif event.key == pygame.K_u and isinstance(item, HealthPotion):
                    success, message = self.player.use_potion(index)
                    self.show_message(message)

            self.pending_equip = None

    def update(self):
        if not self.running:
            return

        if self.game_over.visible:
            return

        if self.combat.in_combat:
            self.combat.process_combat_turn()
        else:
            self.update_camera()

            combat_triggered = False
            for monster in self.monsters:
                if combat_triggered:
                    break
                    
                if isinstance(monster, ChestMonster):
                    continue
                    
                dist_x = abs(self.player.x - monster.x)
                dist_y = abs(self.player.y - monster.y)
                if dist_x <= 6 and dist_y <= 6:
                    if random.random() < 0.02:
                        dx = 1 if self.player.x > monster.x else (-1 if self.player.x < monster.x else 0)
                        dy = 1 if self.player.y > monster.y else (-1 if self.player.y < monster.y else 0)
                        
                        moved = False
                        
                        if dx != 0:
                            new_x = monster.x + dx
                            new_y = monster.y
                            if new_x == self.player.x and new_y == self.player.y:
                                self.combat.start_combat(monster)
                                combat_triggered = True
                                break
                            elif self.dungeon.is_walkable(new_x, new_y):
                                blocked = False
                                for m in self.monsters:
                                    if m != monster and m.x == new_x and m.y == new_y:
                                        blocked = True
                                        break
                                if not blocked:
                                    monster.x = new_x
                                    moved = True
                        
                        if not combat_triggered and dy != 0:
                            new_x = monster.x
                            new_y = monster.y + dy
                            if new_x == self.player.x and new_y == self.player.y:
                                self.combat.start_combat(monster)
                                combat_triggered = True
                                break
                            elif self.dungeon.is_walkable(new_x, new_y):
                                blocked = False
                                for m in self.monsters:
                                    if m != monster and m.x == new_x and m.y == new_y:
                                        blocked = True
                                        break
                                if not blocked:
                                    monster.y = new_y

        if self.message_timer > 0:
            self.message_timer -= 1

    def draw(self):
        self.screen.fill(BLACK)

        self.dungeon.draw(self.screen, int(self.camera_x), int(self.camera_y))

        for monster in self.monsters:
            screen_x = (monster.x - int(self.camera_x)) * TILE_SIZE
            screen_y = (monster.y - int(self.camera_y)) * TILE_SIZE
            
            if 0 <= screen_x < SCREEN_WIDTH and 0 <= screen_y < SCREEN_HEIGHT:
                monster.draw(self.screen, int(self.camera_x), int(self.camera_y))
                if not isinstance(monster, ChestMonster) or not monster.is_disguised:
                    monster.draw_health_bar(self.screen, int(self.camera_x), int(self.camera_y))

        self.player.draw(self.screen, int(self.camera_x), int(self.camera_y))
        self.player.draw_health_bar(self.screen, int(self.camera_x), int(self.camera_y))

        self.hud.draw(self.screen)

        self.combat.draw(self.screen)

        self.inventory_ui.draw(self.screen)

        self.help_ui.draw(self.screen)

        self.game_over.draw(self.screen)

        if self.message_timer > 0:
            alpha = min(255, self.message_timer)
            msg_surface = pygame.Surface((SCREEN_WIDTH, 40), pygame.SRCALPHA)
            msg_surface.fill((0, 0, 0, alpha // 2))
            
            text = self.font_medium.render(self.message, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 20))
            msg_surface.blit(text, text_rect)
            
            self.screen.blit(msg_surface, (0, SCREEN_HEIGHT - 60))

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
