import pygame
from config import GameConfig
from utils import lerp

class UIManager:
    def __init__(self):
        self.font_large = pygame.font.SysFont("arial", 48, bold=True)
        self.font_med = pygame.font.SysFont("arial", 24, bold=True)
        self.font_small = pygame.font.SysFont("arial", 18)
        self.transition_alpha = 0
        self.transition_state = 0

    def draw_hud(self, screen: pygame.Surface, vehicle, level_name: str):
        pygame.draw.rect(screen, (0, 0, 0, 150), (0, 0, GameConfig.WIDTH, 50))
        screen.blit(self.font_med.render(f"Level: {level_name}", True, (255, 255, 255)), (20, 10))
        
        speed = abs(vehicle.vx) * 10
        screen.blit(self.font_med.render(f"{int(speed)} km/h", True, (0, 255, 0)), (250, 10))
        
        pygame.draw.rect(screen, (100, 100, 100), (400, 15, 150, 20), border_radius=10)
        fuel_width = int(150 * (vehicle.fuel / 100.0))
        color = (0, 255, 0) if vehicle.fuel > 30 else (255, 0, 0)
        pygame.draw.rect(screen, color, (400, 15, fuel_width, 20), border_radius=10)
        screen.blit(self.font_small.render("FUEL", True, (255, 255, 255)), (410, 18))

        pygame.draw.rect(screen, (100, 100, 100), (600, 15, 150, 20), border_radius=10)
        hp_width = int(150 * (vehicle.health / 100.0))
        pygame.draw.rect(screen, (255, 50, 50), (600, 15, hp_width, 20), border_radius=10)
        screen.blit(self.font_small.render("HP", True, (255, 255, 255)), (610, 18))

    def draw_pause_button(self, screen: pygame.Surface):
        pause_rect = pygame.Rect(GameConfig.WIDTH - 70, 10, 50, 30)
        pygame.draw.rect(screen, (100, 100, 100), pause_rect, border_radius=5)
        pygame.draw.rect(screen, (255, 255, 255), pause_rect, 2, border_radius=5)
        pause_text = self.font_small.render("II", True, (255, 255, 255))
        screen.blit(pause_text, (pause_rect.centerx - pause_text.get_width()//2, 
                                  pause_rect.centery - pause_text.get_height()//2))
        return pause_rect

    def draw_pause_menu(self, screen: pygame.Surface, mouse_pos: tuple):
        overlay = pygame.Surface((GameConfig.WIDTH, GameConfig.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        menu_rect = pygame.Rect(GameConfig.WIDTH//2 - 150, GameConfig.HEIGHT//2 - 100, 300, 200)
        pygame.draw.rect(screen, (40, 40, 60), menu_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), menu_rect, 3, border_radius=10)
        
        title = self.font_large.render("PAUSED", True, (255, 255, 255))
        screen.blit(title, (GameConfig.WIDTH//2 - title.get_width()//2, GameConfig.HEIGHT//2 - 80))
        
        resume_rect = pygame.Rect(GameConfig.WIDTH//2 - 120, GameConfig.HEIGHT//2 - 20, 240, 40)
        main_menu_rect = pygame.Rect(GameConfig.WIDTH//2 - 120, GameConfig.HEIGHT//2 + 30, 240, 40)
        
        resume_hover = resume_rect.collidepoint(mouse_pos)
        menu_hover = main_menu_rect.collidepoint(mouse_pos)
        
        resume_color = (0, 180, 100) if resume_hover else (0, 120, 60)
        menu_color = (180, 100, 0) if menu_hover else (120, 60, 0)
        
        pygame.draw.rect(screen, resume_color, resume_rect, border_radius=5)
        pygame.draw.rect(screen, (255, 255, 255), resume_rect, 2, border_radius=5)
        resume_text = self.font_med.render("RESUME", True, (255, 255, 255))
        screen.blit(resume_text, (resume_rect.centerx - resume_text.get_width()//2, 
                                   resume_rect.centery - resume_text.get_height()//2))
        
        pygame.draw.rect(screen, menu_color, main_menu_rect, border_radius=5)
        pygame.draw.rect(screen, (255, 255, 255), main_menu_rect, 2, border_radius=5)
        menu_text = self.font_med.render("MAIN MENU", True, (255, 255, 255))
        screen.blit(menu_text, (main_menu_rect.centerx - menu_text.get_width()//2, 
                                main_menu_rect.centery - menu_text.get_height()//2))
        
        return resume_rect, main_menu_rect

    def draw_menu(self, screen: pygame.Surface, buttons: list, mouse_pos: tuple):
        screen.fill((20, 20, 30))
        title = self.font_large.render("CAR ADVENTURE", True, (255, 200, 50))
        screen.blit(title, (GameConfig.WIDTH//2 - title.get_width()//2 + 3, 103))
        screen.blit(self.font_large.render("CAR ADVENTURE", True, (255, 255, 255)), (GameConfig.WIDTH//2 - title.get_width()//2, 100))

        for i, btn in enumerate(buttons):
            rect = pygame.Rect(GameConfig.WIDTH//2 - 150, 220 + i * 70, 300, 50)
            hover = rect.collidepoint(mouse_pos)
            color = (0, 180, 100) if hover else (0, 120, 60)
            pygame.draw.rect(screen, color, rect, border_radius=8)
            pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=8)
            text = self.font_med.render(btn["text"], True, (255, 255, 255))
            screen.blit(text, (rect.centerx - text.get_width()//2, rect.centery - text.get_height()//2))

    def draw_overlay(self, screen: pygame.Surface, title: str, subtitle: str):
        s = pygame.Surface((GameConfig.WIDTH, GameConfig.HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180))
        screen.blit(s, (0, 0))
        t_surf = self.font_large.render(title, True, (255, 255, 255))
        s_surf = self.font_med.render(subtitle, True, (200, 200, 200))
        screen.blit(t_surf, (GameConfig.WIDTH//2 - t_surf.get_width()//2, GameConfig.HEIGHT//2 - 40))
        screen.blit(s_surf, (GameConfig.WIDTH//2 - s_surf.get_width()//2, GameConfig.HEIGHT//2 + 20))

    def update_transition(self):
        if self.transition_state == 1:
            self.transition_alpha = min(255, self.transition_alpha + 15)
            if self.transition_alpha >= 255:
                self.transition_state = 0
        elif self.transition_state == 2:
            self.transition_alpha = max(0, self.transition_alpha - 15)