import os
import logging
from dataclasses import dataclass
from typing import List, Dict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("CarAdventure")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

@dataclass
class GameConfig:
    WIDTH: int = 1024
    HEIGHT: int = 600
    FPS: int = 60
    GRAVITY: float = 0.4
    SAVE_FILE: str = "save_data.json"

LEVELS: List[Dict] = [
    {"id": 1, "country": "1", "bg_image": "bg1.png", "ground_color": (210, 180, 140), "length": 4000, "roughness": 0.5},
    {"id": 2, "country": "2", "bg_image": "bg2.png", "ground_color": (100, 150, 100), "length": 4500, "roughness": 0.6},
    {"id": 3, "country": "3", "bg_image": "bg3.png", "ground_color": (220, 230, 240), "length": 5000, "roughness": 0.7},
    {"id": 4, "country": "4", "bg_image": "bg4.png", "ground_color": (139, 69, 19), "length": 5500, "roughness": 0.8},
    {"id": 5, "country": "5", "bg_image": "bg5.png", "ground_color": (178, 34, 34), "length": 6000, "roughness": 0.9},
    {"id": 6, "country": "6", "bg_image": "bg6.png", "ground_color": (240, 240, 240), "length": 6500, "roughness": 1.0},
    {"id": 7, "country": "7", "bg_image": "bg7.png", "ground_color": (139, 119, 101), "length": 7000, "roughness": 0.7},
    {"id": 8, "country": "8", "bg_image": "bg8.png", "ground_color": (101, 67, 33), "length": 7500, "roughness": 1.2},
    {"id": 9, "country": "9", "bg_image": "bg9.png", "ground_color": (34, 139, 34), "length": 8000, "roughness": 0.9},
    {"id": 10, "country": "10", "bg_image": "bg10.png", "ground_color": (139, 90, 43), "length": 9000, "roughness": 1.1}
]