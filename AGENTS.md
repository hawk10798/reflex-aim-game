# AGENTS.md

This file provides guidelines and context for automated agents working on this project.

## Project Overview

- **Language:** Python
- **Framework:** pygame (for 2D graphics and game loop)
- **Entry Point:** `python game.py`
- **Single File Architecture:** All game logic resides in `game.py`

## Dependencies

| Package | Purpose |
| ------- | ------- |
| `pygame` | 2D graphics, game loop, input handling, sound |

## Code Style Guidelines

When making contributions, follow these conventions:

### Naming Conventions
- **Constants:** `SCREAMING_SNAKE_CASE` (e.g., `WIDTH`, `TARGET_RADIUS`, `TIMER_START_MS`)
- **Functions:** `snake_case` (e.g., `lerp_color`, `random_target_pos`, `make_explosion`)
- **Variables:** `snake_case` (e.g., `active_pos`, `wrong_timer`, `score`)

### Code Organization
- Use section headers with box characters: `# ── Section Name ──`
- Group related constants together at the top of the file
- Helper functions should precede the main game loop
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

## Project Structure

```
game.py          # Main game file (entry point)
requirements.txt # Python dependencies (optional)
README.md        # Project documentation
AGENTS.md        # This file
```

## Key Components

### Core Features

- Real-time gameplay with 60 FPS rendering
- Particle explosion effects on successful hits
- Gradient-styled UI buttons with hover effects
- Smooth color transitions and animations

### Controls

- Mouse click - Select target / interact with buttons
- ESC - Quit game

### Difficulty Levels

Easy, Medium, Hard

## Game States

The game implements three main states:
- `start` - Title screen with difficulty selection
- `playing` - Active gameplay with timer
- `gameover` - Score display with replay option

## Adding New Features

1. **Visual Effects:** Add functions similar to `make_explosion()` and `lerp_color()`
2. **UI Elements:** Follow the pattern in `draw_button()` for consistent styling
3. **Game Mechanics:** Extend the main loop in the `playing` state
4. **Difficulty Tuning:** Adjust constants in the `TIMER_*` range

## Testing

This project uses manual gameplay testing. When adding features:
1. Test all three difficulty levels
2. Verify timer behavior is correct
3. Check visual effects render properly
4. Ensure game over conditions work

## Common Commands

```bash
# Install dependencies
pip install pygame

# Run the game
python game.py

# Development (no special commands needed - single file)
```

## Color Palette

The game uses a dark theme with neon accents:
- Background: Dark gray/black tones
- Active Target: Cyan (`TARGET_ACTIVE`)
- Inactive/Error: Red tones
- UI Buttons: Purple gradients
- Timer Bar: Green → Yellow → Red gradient

