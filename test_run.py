import sys
import traceback

try:
    print("正在初始化...")
    
    import pygame
    print("Pygame 导入成功")
    
    pygame.init()
    print("Pygame 初始化成功")
    
    print("尝试创建窗口...")
    screen = pygame.display.set_mode((800, 600))
    print("窗口创建成功")
    
    pygame.display.set_caption("测试")
    print("标题设置成功")
    
    print("测试循环...")
    clock = pygame.time.Clock()
    running = True
    frame_count = 0
    
    while running and frame_count < 10:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        screen.fill((0, 0, 0))
        pygame.display.flip()
        clock.tick(60)
        frame_count += 1
        print(f"帧 {frame_count}")
    
    print("基础 Pygame 测试成功！")
    
    print("\n现在尝试运行完整游戏...")
    from main import Game
    
    print("创建游戏实例...")
    game = Game()
    print("游戏实例创建成功！")
    
    print("运行游戏...")
    game.run()
    
except Exception as e:
    print("\n=== 错误 ===")
    print(f"错误类型: {type(e).__name__}")
    print(f"错误信息: {e}")
    print("\n=== 堆栈跟踪 ===")
    traceback.print_exc()
    print("\n=== 按任意键退出 ===")
    input()
    sys.exit(1)
