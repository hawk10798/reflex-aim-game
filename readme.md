# Game Center

A collection of reflex and skill-based games built with Python and pygame.

## Table of Contents
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Available Games](#available-games)
- [Adding New Games](#adding-new-games)
- [Contributing](#contributing)

## Requirements

- Python 3.8+
- pygame

## Installation

1. Install the dependencies:
```sh
pip install -r requirements.txt
```

Or install pygame directly:
```sh
pip install pygame
```

## Usage

Start the game by running:
```sh
python game.py
```

Navigate the menu and click on a game to play.

## Available Games

### Reflex Aim
Test your reflexes by clicking targets before time runs out. Choose from Easy, Medium, or Hard difficulty.

**Controls:**
- **Mouse click** - Select the target
- **ESC** - Quit to menu

## Adding New Games

New games can be added by creating a file in the `games/` directory. Each game must:

1. Implement a `run(screen, clock, fonts)` function
2. Include a `generate_thumbnail()` function that returns a 120x80 px pygame.Surface
3. Return `(score, difficulty)` on completion, or `None` if ESC is pressed

Register the game in `games/__init__.py` to add it to the menu.

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.
