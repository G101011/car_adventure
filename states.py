import pygame
import random
from config import GameConfig, LEVELS, logger
from world import ProceduralTerrain, ParallaxBackground
from entities import Vehicle, ParticleSystem, Flag, Obstacle
from ui import UIManager
from utils import SaveManager, lerp

class GameState:
    def __init__(self):
        self.save_manager = SaveManager(GameConfig.SAVE_FILE)
        self.ui = UIManager()
        self.state = "MENU"
        self.current_level_idx = 0
        self.vehicle = None
        self.terrain = None
        self.bg = None
        self.flag = None
        self.obstacles = []
        self.particles = ParticleSystem()
        self.camera_x = 0.0
        
        # Pause variables
        self.is_paused = False
        self.pause_btn_rect = None
        self.resume_btn_rect = None
        self.main_menu_btn_rect = None

        self.buttons = [
            {"text": "START NEW GAME", "action": "START"},
            {"text": "CONTINUE", "action": "CONTINUE"},
            {"text": "LEVEL SELECT", "action": "LEVEL_SELECT"},
            {"text": "EXIT", "action": "EXIT"}
        ]

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return "QUIT"
            
        # Handle ESC key for pausing
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.state == "PLAY":
                self.is_paused = not self.is_paused
                return None
            elif self.state in ["MENU", "LEVEL_SELECT"]:
                return "QUIT"

        # Handle mouse clicks
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Pause button click
            if self.state == "PLAY" and not self.is_paused:
                if self.pause_btn_rect and self.pause_btn_rect.collidepoint(event.pos):
                    self.is_paused = True
                    return None
            
            # Pause menu buttons click
            if self.is_paused:
                if self.resume_btn_rect and self.resume_btn_rect.collidepoint(event.pos):
                    self.is_paused = False
                    return None
                elif self.main_menu_btn_rect and self.main_menu_btn_rect.collidepoint(event.pos):
                    self.is_paused = False
                    self.state = "MENU"
                    return None

            # Main Menu buttons
            if self.state == "MENU":
                for btn in self.buttons:
                    rect = pygame.Rect(GameConfig.WIDTH//2 - 150, 220 + self.buttons.index(btn) * 70, 300, 50)
                    if rect.collidepoint(event.pos):
                        if btn["action"] == "START":
                            self.start_level(0)
                        elif btn["action"] == "CONTINUE":
                            data = self.save_manager.load()
                            self.start_level(data["current_level"] - 1)
                        elif btn["action"] == "LEVEL_SELECT":
                            self.state = "LEVEL_SELECT"
                        elif btn["action"] == "EXIT":
                            return "QUIT"

            # Level Select buttons
            elif self.state == "LEVEL_SELECT":
                data = self.save_manager.load()
                unlocked = data["unlocked_level"]
                for i in range(10):
                    rect = pygame.Rect(100 + (i % 5) * 160, 150 + (i // 5) * 100, 140, 80)
                    if rect.collidepoint(event.pos) and i < unlocked:
                        self.start_level(i)
                        break

            # End screen buttons (Spacebar is handled below, but mouse could be added later)
            elif self.state in ["GAME_OVER", "VICTORY", "LEVEL_COMPLETE"]:
                pass 

        # Handle Spacebar for end screens
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if self.state in ["GAME_OVER", "VICTORY", "LEVEL_COMPLETE"]:
                if self.state == "LEVEL_COMPLETE":
                    self.start_level(self.current_level_idx + 1)
                elif self.state == "GAME_OVER":
                    self.start_level(self.current_level_idx)
                else:
                    self.state = "MENU"

        return None

    def start_level(self, idx: int):
        if idx >= len(LEVELS):
            self.state = "VICTORY"
            return
            
        self.current_level_idx = idx
        level_data = LEVELS[idx]
        logger.info(f"Starting Level {idx + 1}: {level_data['country']}")
        
        self.terrain = ProceduralTerrain(level_data)
        self.bg = ParallaxBackground(level_data)
        self.vehicle = Vehicle(100, 300)
        self.flag = Flag(level_data["length"] - 200, is_final=(idx == 9))
        self.particles = ParticleSystem()
        self.camera_x = 0.0
        self.is_paused = False
        
        self.obstacles = []
        random.seed(idx)
        for _ in range(5 + idx):
            obs_x = random.randint(400, level_data["length"] - 400)
            obs_y = self.terrain.get_height(obs_x)
            self.obstacles.append(Obstacle(obs_x, obs_y))
            
        self.state = "PLAY"

    def update(self, controller):
        self.ui.update_transition()

        # Skip updates if paused
        if self.state == "PLAY" and not self.is_paused and self.vehicle:
            self.vehicle.update(self.terrain, controller)
            
            target_cam = self.vehicle.x - GameConfig.WIDTH // 3
            self.camera_x = lerp(self.camera_x, target_cam, 0.1)
            if self.camera_x < 0: self.camera_x = 0

            if abs(self.vehicle.vx) > 0.1:
                self.vehicle.fuel -= 0.05
            
            if self.vehicle.on_ground and abs(self.vehicle.vx) > 2:
                self.particles.emit(self.vehicle.x - 40, self.vehicle.y + 20, 1, (150, 140, 130), 2)

            car_rect = pygame.Rect(self.vehicle.x - 30, self.vehicle.y - 20, 60, 40)
            for obs in self.obstacles:
                obs_rect = pygame.Rect(obs.x - 20, obs.y - 40, 40, 40)
                if car_rect.colliderect(obs_rect):
                    self.vehicle.health -= 1
                    self.vehicle.vx *= -0.5

            if self.vehicle.health <= 0 or self.vehicle.fuel <= 0:
                self.state = "GAME_OVER"

            if self.vehicle.x >= self.flag.x:
                self.state = "LEVEL_COMPLETE" if self.current_level_idx < 9 else "VICTORY"
                if self.state == "LEVEL_COMPLETE":
                    data = self.save_manager.load()
                    if self.current_level_idx + 2 > data["unlocked_level"]:
                        data["unlocked_level"] = self.current_level_idx + 2
                        data["current_level"] = self.current_level_idx + 2
                        self.save_manager.save(data)

    def draw(self, screen: pygame.Surface, mouse_pos):
        if self.state == "MENU":
            self.ui.draw_menu(screen, self.buttons, mouse_pos)
            
        elif self.state == "LEVEL_SELECT":
            screen.fill((30, 30, 40))
            title = self.ui.font_large.render("SELECT LEVEL", True, (255, 255, 255))
            screen.blit(title, (GameConfig.WIDTH//2 - title.get_width()//2, 50))
            
            data = self.save_manager.load()
            unlocked = data["unlocked_level"]
            for i in range(10):
                rect = pygame.Rect(100 + (i % 5) * 160, 150 + (i // 5) * 100, 140, 80)
                is_unlocked = i < unlocked
                color = (0, 150, 0) if is_unlocked else (80, 80, 80)
                pygame.draw.rect(screen, color, rect, border_radius=8)
                pygame.draw.rect(screen, (255,255,255), rect, 2, border_radius=8)
                txt = self.ui.font_med.render(f"LVL {i+1}", True, (255,255,255))
                screen.blit(txt, (rect.centerx - txt.get_width()//2, rect.centery - txt.get_height()//2))
                if not is_unlocked:
                    lock = self.ui.font_med.render("", True, (200,200,200))
                    screen.blit(lock, (rect.centerx - lock.get_width()//2, rect.centery + 10))

        elif self.state in ["PLAY", "GAME_OVER", "LEVEL_COMPLETE", "VICTORY"]:
            self.bg.draw(screen, self.camera_x)
            self.terrain.draw(screen, self.camera_x)
            
            for obs in self.obstacles:
                obs.draw(screen, self.camera_x)
                
            self.flag.draw(screen, self.camera_x, self.terrain)
            self.vehicle.draw(screen, self.camera_x)
            self.particles.update_and_draw(screen, self.camera_x)
            self.ui.draw_hud(screen, self.vehicle, LEVELS[self.current_level_idx]["country"])

            # Draw Pause Button (only if playing and not paused)
            if self.state == "PLAY":
                if not self.is_paused:
                    self.pause_btn_rect = self.ui.draw_pause_button(screen)
                else:
                    self.resume_btn_rect, self.main_menu_btn_rect = self.ui.draw_pause_menu(screen, mouse_pos)

            if self.state == "GAME_OVER":
                reason = "Out of Fuel" if self.vehicle.fuel <= 0 else "Vehicle Destroyed"
                self.ui.draw_overlay(screen, "GAME OVER", f"{reason} | Press SPACE to Retry")
            elif self.state == "LEVEL_COMPLETE":
                self.ui.draw_overlay(screen, "LEVEL COMPLETE!", "Press SPACE for Next Level")
            elif self.state == "VICTORY":
                self.ui.draw_overlay(screen, "🏆 WORLD CHAMPION! ", "All 10 Countries Conquered! Press SPACE for Menu")

        if self.ui.transition_alpha > 0:
            s = pygame.Surface((GameConfig.WIDTH, GameConfig.HEIGHT))
            s.fill((0, 0, 0))
            s.set_alpha(self.ui.transition_alpha)
            screen.blit(s, (0, 0))