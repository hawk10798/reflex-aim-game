from dataclasses import dataclass
from typing import Callable, Optional, Tuple
import pygame

from games import reflex


@dataclass
class GameInfo:
    name: str
    description: str
    run: Callable[[pygame.Surface, pygame.time.Clock, tuple], Optional[Tuple[int, str]]]
    thumbnail: Optional[pygame.Surface] = None


def load_games():
    games = {}

    reflex_thumb = reflex.generate_thumbnail()
    games["reflex"] = GameInfo(
        name="Reflex Aim",
        description="Test your reflexes by clicking targets before time runs out",
        run=reflex.run,
        thumbnail=reflex_thumb
    )

    return games


GAME_REGISTRY = load_games()
