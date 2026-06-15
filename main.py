import pygame
import sys
import os
from config import GameConfig, logger, ASSETS_DIR
from states import GameState

class Controller:
    def __init__(self):
        self.keys = pygame.key.get_pressed()

    def update(self):
        self.keys = pygame.key.get_pressed()

    def is_pressed(self, key):
        return self.keys[key]

def main():
    logger.info("Initializing Car Adventure Pro...")
    
    if not os.path.exists(ASSETS_DIR):
        logger.error(f"Assets directory not found: {ASSETS_DIR}")
        logger.error("Please create an 'assets' folder next to main.py and add your images!")
        input("Press Enter to exit...")
        return

    pygame.init()
    pygame.display.set_caption("Car Adventure Pro")
    screen = pygame.display.set_mode((GameConfig.WIDTH, GameConfig.HEIGHT))
    clock = pygame.time.Clock()
    
    controller = Controller()
    game_state = GameState()

    logger.info("Starting main loop...")
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            result = game_state.handle_event(event)
            if result == "QUIT":
                running = False

        controller.update()
        game_state.update(controller)
        game_state.draw(screen, mouse_pos)
        
        pygame.display.flip()
        clock.tick(GameConfig.FPS)

    logger.info("Shutting down gracefully.")
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()