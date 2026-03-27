# AGENTS.md

This file provides guidelines and context for automated agents working on this project.

## Project Overview

- **Language:** Python
- **Framework:** pygame (for 2D graphics and game loop)
- **Entry Point:** `python game.py`
- **Architecture:** Multi-game launcher with individual game modules

## Project Structure

```
game.py              # Main menu and game launcher
games/
    __init__.py      # Game registry (GAME_REGISTRY)
    reflex.py        # Reflex Aim game
requirements.txt     # Python dependencies
README.md            # Project documentation
AGENTS.md            # This file
```

## Dependencies

| Package | Purpose |
| ------- | ------- |
| `pygame` | 2D graphics, game loop, input handling, sound |

## Adding New Games

To add a new game to the menu:

1. Create a new file in `games/` (e.g., `games/memory.py`)
2. Implement a `run(screen, clock, fonts)` function that:
   - Takes `screen` (pygame.Surface), `clock` (pygame.time.Clock), `fonts` (tuple of 6 fonts)
   - Returns `(score, difficulty)` on completion, or `None` if quit via ESC
   - Includes a `generate_thumbnail()` function returning a pygame.Surface (120x80 px)
3. Register the game in `games/__init__.py` by importing and adding to `load_games()`

Example game structure:
```python
def generate_thumbnail():
    thumb = pygame.Surface((120, 80), pygame.SRCALPHA)
    # Draw thumbnail preview...
    return thumb

def run(screen, clock, fonts):
    # Game implementation
    return score, difficulty
```

## Code Style Guidelines

When making contributions, follow these conventions:

### Naming Conventions
- **Constants:** `SCREAMING_SNAKE_CASE` (e.g., `WIDTH`, `TARGET_RADIUS`, `TIMER_START_MS`)
- **Functions:** `snake_case` (e.g., `lerp_color`, `random_target_pos`, `make_explosion`)
- **Variables:** `snake_case` (e.g., `active_pos`, `wrong_timer`, `score`)

### Code Organization
- Each game is self-contained in its own file under `games/`
- Use section headers with box characters: `# ── Section Name ──`
- Group related constants together at the top of the file
- Helper functions should precede the main game logic
- Keep functions focused and under 50 lines when possible

### Comments
- Use inline comments sparingly to explain non-obvious logic
- Function-level documentation is not required but welcome
- Do NOT add docstrings unless explicitly needed

### Formatting
- 4 spaces for indentation (no tabs)
- Spaces around operators: `a + b` not `a+b`
- No trailing whitespace
- One blank line between function definitions

## Game States

Each game implements three main states:
- `start` - Game-specific start screen (e.g., difficulty selection)
- `playing` - Active gameplay
- `gameover` - Score display with replay option

## Common Commands

```bash
# Install dependencies
pip install pygame

# Run the game
python game.py
```

## Color Palette

The game uses a dark theme with neon accents:
- Background: Dark gray/black tones (`BG`)
- Active Target: Cyan (`TARGET_ACTIVE`)
- Inactive/Error: Red tones (`TARGET_WRONG`)
- UI Buttons: Purple gradients (`BUTTON_A`, `BUTTON_B`)
- Timer Bar: Green → Yellow → Red gradient

## Testing

This project uses manual gameplay testing. When adding features:
1. Test all three difficulty levels
2. Verify timer behavior is correct
3. Check visual effects render properly
4. Ensure game over conditions work
5. Test ESC key returns to menu correctly
