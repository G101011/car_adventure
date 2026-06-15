import pygame
import math
import os
from config import GameConfig, ASSETS_DIR, logger
from utils import lerp

class ProceduralTerrain:
    def __init__(self, level_data: dict):
        self.level_data = level_data
        self.base_y = GameConfig.HEIGHT - 100
        self.length = level_data["length"]
        self.roughness = level_data["roughness"]
        self.ground_color = level_data["ground_color"]

    def get_height(self, x: float) -> float:
        if x < 0 or x > self.length:
            return self.base_y
        h1 = math.sin(x * 0.002) * 60 * self.roughness
        h2 = math.sin(x * 0.005) * 30 * self.roughness
        h3 = math.sin(x * 0.01) * 10 * self.roughness
        return self.base_y - (h1 + h2 + h3)

    def draw(self, screen: pygame.Surface, camera_x: float):
        start_x = int(camera_x)
        end_x = int(camera_x + GameConfig.WIDTH + 50)
        
        points = []
        for x in range(start_x, end_x, 5):
            y = self.get_height(x)
            points.append((x - camera_x, y))
        
        points.append((GameConfig.WIDTH, GameConfig.HEIGHT))
        points.append((0, GameConfig.HEIGHT))
        
        pygame.draw.polygon(screen, self.ground_color, points)
        
        if len(points) > 2:
            pygame.draw.lines(screen, (34, 139, 34), False, points[:-2], 5)
            pygame.draw.lines(screen, (50, 205, 50), False, points[:-2], 2)

class ParallaxBackground:
    def __init__(self, level_data: dict):
        self.bg_image = None
        bg_file = level_data.get("bg_image")
        if bg_file:
            try:
                bg_path = os.path.join(ASSETS_DIR, bg_file)
                raw_img = pygame.image.load(bg_path).convert()
                self.bg_image = pygame.transform.scale(raw_img, (GameConfig.WIDTH * 2, GameConfig.HEIGHT))
                logger.info(f"Loaded background: {bg_file}")
            except Exception as e:
                logger.warning(f"Could not load {bg_file}: {e}. Using fallback gradient.")

    def draw(self, screen: pygame.Surface, camera_x: float):
        if self.bg_image:
            bg_width = self.bg_image.get_width()
            offset_x = -(camera_x * 0.3) % bg_width
            screen.blit(self.bg_image, (offset_x - bg_width, 0))
            screen.blit(self.bg_image, (offset_x, 0))
            screen.blit(self.bg_image, (offset_x + bg_width, 0))
        else:
            for y in range(GameConfig.HEIGHT):
                ratio = y / GameConfig.HEIGHT
                r = int(lerp(100, 200, ratio))
                g = int(lerp(150, 220, ratio))
                b = int(lerp(200, 230, ratio))
                pygame.draw.line(screen, (r, g, b), (0, y), (GameConfig.WIDTH, y))