import pygame
import math
import os
import random
from config import GameConfig, ASSETS_DIR, logger
from utils import clamp, lerp

class Particle:
    def __init__(self, x: float, y: float, vx: float, vy: float, life: float, color: tuple, size: float):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.life = self.max_life = life
        self.color = color
        self.size = size

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 0.02
        self.size *= 0.95

    def draw(self, screen: pygame.Surface, camera_x: float):
        if self.life > 0:
            alpha = int((self.life / self.max_life) * 255)
            s = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (int(self.size), int(self.size)), int(self.size))
            screen.blit(s, (self.x - camera_x - self.size, self.y - self.size))

class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, count, color, speed_range):
        for _ in range(count):
            vx = random.uniform(-speed_range, speed_range)
            vy = random.uniform(-speed_range, 0)
            life = random.uniform(0.5, 1.5)
            size = random.uniform(2, 6)
            self.particles.append(Particle(x, y, vx, vy, life, color, size))

    def update_and_draw(self, screen: pygame.Surface, camera_x: float):
        self.particles = [p for p in self.particles if p.life > 0]
        for p in self.particles:
            p.update()
            p.draw(screen, camera_x)

class Vehicle:
    def __init__(self, x: float, y: float):
        self.x, self.y = x, y
        self.vx, self.vy = 0.0, 0.0
        self.angle = 0.0
        self.angular_vel = 0.0
        
        self.width = 120
        self.height = 60
        self.wheel_offset_x = 40
        self.wheel_offset_y = 20
        self.wheel_radius = 15
        
        self.spring_k = 0.2
        self.damping = 0.85
        self.engine_power = 0.4
        self.max_speed = 15
        self.friction = 0.96

        self.on_ground = False
        self.fuel = 100.0
        self.health = 100.0

        self.car_image = None
        try:
            raw_car = pygame.image.load(os.path.join(ASSETS_DIR, "car.png")).convert_alpha()
            self.car_image = pygame.transform.scale(raw_car, (self.width, self.height))
            logger.info("Loaded car.png")
        except Exception as e:
            logger.warning(f"Could not load car.png: {e}")

    def update(self, terrain, controller):
        self.vy += GameConfig.GRAVITY

        throttle = 0
        if controller.is_pressed(pygame.K_RIGHT) or controller.is_pressed(pygame.K_d):
            throttle = self.engine_power
        elif controller.is_pressed(pygame.K_LEFT) or controller.is_pressed(pygame.K_a):
            throttle = -self.engine_power

        if controller.is_pressed(pygame.K_UP) or controller.is_pressed(pygame.K_w):
            if self.on_ground:
                self.vy = -14.0
                self.on_ground = False
            else:
                self.vy -= 0.3

        cos_a, sin_a = math.cos(self.angle), math.sin(self.angle)
        
        rear_wx = self.x - self.wheel_offset_x * cos_a + self.wheel_offset_y * sin_a
        front_wx = self.x + self.wheel_offset_x * cos_a + self.wheel_offset_y * sin_a
        
        rear_gy = terrain.get_height(rear_wx)
        front_gy = terrain.get_height(front_wx)
        
        rear_wy = self.y - self.wheel_offset_x * sin_a - self.wheel_offset_y * cos_a
        front_wy = self.y + self.wheel_offset_x * sin_a - self.wheel_offset_y * cos_a

        self.on_ground = False
        torque = 0

        if rear_wy + self.wheel_radius >= rear_gy:
            penetration = (rear_wy + self.wheel_radius) - rear_gy
            force = penetration * self.spring_k
            self.vy -= force * 0.5
            self.y -= force * 0.3
            torque -= force * self.wheel_offset_x * 0.01
            self.on_ground = True

        if front_wy + self.wheel_radius >= front_gy:
            penetration = (front_wy + self.wheel_radius) - front_gy
            force = penetration * self.spring_k
            self.vy -= force * 0.5
            self.y -= force * 0.3
            torque += force * self.wheel_offset_x * 0.01
            self.on_ground = True

        # --- CEILING COLLISION ---
        CEILING_Y = 80
        if self.y < CEILING_Y:
            self.y = CEILING_Y
            if self.vy < 0:
                self.vy = 0

        air_multiplier = 1.0 if self.on_ground else 0.6
        self.vx += throttle * cos_a * air_multiplier
        self.vy += throttle * sin_a * air_multiplier

        self.vx *= self.friction
        self.vx = clamp(self.vx, -self.max_speed, self.max_speed)
        self.vy = clamp(self.vy, -15, 15)
        
        self.angular_vel += torque * 0.001
        self.angular_vel *= 0.95
        self.angle += self.angular_vel
        
        if not self.on_ground:
            self.angular_vel += (0 - self.angle) * 0.02

        self.x += self.vx
        self.y += self.vy

        if self.y > GameConfig.HEIGHT + 200:
            self.health = 0

    def draw(self, screen: pygame.Surface, camera_x: float):
        if self.car_image:
            rotated_car = pygame.transform.rotate(self.car_image, -math.degrees(self.angle))
            new_rect = rotated_car.get_rect(center=(self.x - camera_x, self.y - 10))
            screen.blit(rotated_car, new_rect.topleft)
        else:
            pygame.draw.rect(screen, (200, 50, 50), (self.x - camera_x - 30, self.y - 20, 60, 20))

class Flag:
    def __init__(self, x: float, is_final: bool):
        self.x = x
        self.is_final = is_final
        self.flag_image = None
        try:
            raw_flag = pygame.image.load(os.path.join(ASSETS_DIR, "flag.png")).convert_alpha()
            self.flag_image = pygame.transform.scale(raw_flag, (60, 80))
            logger.info("Loaded flag.png")
        except Exception as e:
            logger.warning(f"Could not load flag.png: {e}")

    def draw(self, screen: pygame.Surface, camera_x: float, terrain):
        y = terrain.get_height(self.x)
        x_screen = self.x - camera_x
        
        if self.flag_image:
            screen.blit(self.flag_image, (x_screen - 10, y - 80))
        else:
            pygame.draw.rect(screen, (100, 100, 100), (x_screen, y - 60, 4, 60))
            pygame.draw.polygon(screen, (255, 0, 0), [(x_screen + 4, y - 60), (x_screen + 34, y - 45), (x_screen + 4, y - 30)])

class Obstacle:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 40
        self.obstacle_image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.polygon(self.obstacle_image, (139, 69, 19), [
            (20, 0), (40, 35), (0, 35)
        ])
        pygame.draw.polygon(self.obstacle_image, (160, 82, 45), [
            (20, 5), (35, 35), (20, 35)
        ])

    def draw(self, screen: pygame.Surface, camera_x: float):
        screen.blit(self.obstacle_image, (self.x - camera_x - self.width//2, self.y - self.height))