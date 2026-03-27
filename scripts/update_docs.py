#!/usr/bin/env python3
"""
Documentation Update Script

Automatically updates README.md and AGENTS.md when changes are made to the codebase.
Parses git diff to understand what changed and updates relevant documentation sections.

Usage:
    python scripts/update_docs.py                    # Update from staged/unstaged changes
    python scripts/update_docs.py --base HEAD~1      # Compare against specific commit
    python scripts/update_docs.py --files file1.py   # Explicit file list
"""

import argparse
import subprocess
import re
from pathlib import Path
from typing import Set, Dict, List, Optional
from dataclasses import dataclass


@dataclass
class ChangeInfo:
    """Information about a changed file."""
    path: str
    change_type: str  # added, modified, deleted
    file_type: str    # python, config, test, docs, assets


class DocumentationUpdater:
    """Handles automatic documentation updates based on code changes."""
    
    def __init__(self, base_path: Optional[Path] = None):
        self.base_path = base_path or Path(__file__).parent.parent
        self.readme_path = self.base_path / "README.md"
        self.agents_path = self.base_path / "AGENTS.md"
        
    def get_changed_files(self, base_ref: Optional[str] = None) -> List[ChangeInfo]:
        """Get list of changed files from git diff."""
        cmd = ["git", "diff", "--name-status"]
        if base_ref:
            cmd.append(base_ref)
        
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.base_path)
        if result.returncode != 0:
            print(f"Warning: git diff failed: {result.stderr}")
            return []
        
        changes = []
        for line in result.stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) >= 2:
                status = parts[0]
                path = parts[1]
                
                if status.startswith("R"):
                    change_type = "renamed"
                elif status == "A":
                    change_type = "added"
                elif status == "D":
                    change_type = "deleted"
                else:
                    change_type = "modified"
                
                file_type = self._classify_file(path)
                changes.append(ChangeInfo(path, change_type, file_type))
        
        return changes
    
    def get_staged_files(self) -> List[ChangeInfo]:
        """Get list of staged (cached) files."""
        cmd = ["git", "diff", "--cached", "--name-status"]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.base_path)
        if result.returncode != 0:
            return []
        
        changes = []
        for line in result.stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) >= 2:
                status = parts[0]
                path = parts[1]
                
                if status == "A":
                    change_type = "added"
                else:
                    change_type = "modified"
                
                file_type = self._classify_file(path)
                changes.append(ChangeInfo(path, change_type, file_type))
        
        return changes
    
    def _classify_file(self, path: str) -> str:
        """Classify file type based on path."""
        path_lower = path.lower()
        
        if path_lower.endswith(".py"):
            if "test" in path_lower or path_lower.startswith("tests/"):
                return "test"
            return "python"
        elif path_lower.endswith((".yaml", ".yml", ".json", ".toml", ".ini", ".cfg")):
            return "config"
        elif path_lower.endswith((".md", ".rst", ".txt")):
            return "docs"
        elif path_lower.endswith((".png", ".jpg", ".jpeg", ".gif", ".wav", ".mp3", ".ogg")):
            return "assets"
        elif path_lower in ("setup.py", "pyproject.toml", "requirements.txt", "setup.cfg"):
            return "package"
        else:
            return "other"
    
    def parse_game_features(self) -> Dict[str, List[str]]:
        """Parse game.py to extract features for documentation."""
        game_file = self.base_path / "game.py"
        if not game_file.exists():
            return {"features": [], "controls": [], "difficulty_levels": []}
        
        content = game_file.read_text()
        
        features = []
        controls = []
        difficulty_levels = []
        
        if "def main" in content or "pygame.init()" in content:
            features.append("Real-time gameplay with 60 FPS rendering")
        
        if "TARGET_ACTIVE" in content and "TARGET_INACTIVE" in content:
            features.append("Interactive target with visual feedback")
        
        if "make_explosion" in content and "update_explosion" in content:
            features.append("Particle explosion effects on successful hits")
        
        if "draw_button" in content:
            features.append("Gradient-styled UI buttons with hover effects")
        
        if "lerp_color" in content:
            features.append("Smooth color transitions and animations")
        
        if "difficulty" in content.lower():
            difficulty_levels = ["Easy", "Medium", "Hard"]
        
        if "pygame.mouse" in content:
            controls.append("Mouse click - Select target / interact with buttons")
        
        if "K_ESCAPE" in content:
            controls.append("ESC - Quit game")
        
        return {
            "features": features,
            "controls": controls,
            "difficulty_levels": difficulty_levels
        }
    
    def extract_dependencies(self) -> List[str]:
        """Extract dependencies from the codebase."""
        deps = []
        
        game_file = self.base_path / "game.py"
        if game_file.exists():
            content = game_file.read_text()
            if "import pygame" in content or "from pygame" in content:
                deps.append("pygame")
        
        requirements_file = self.base_path / "requirements.txt"
        if requirements_file.exists():
            deps = []
            for line in requirements_file.read_text().strip().split("\n"):
                line = line.strip()
                if line and not line.startswith("#"):
                    deps.append(line.split(">=")[0].split("==")[0].strip())
        
        return deps
    
    def update_readme(self, changes: List[ChangeInfo]) -> bool:
        """Update README.md based on changed files."""
        if not self.readme_path.exists():
            print("README.md not found, skipping update")
            return False
        
        content = self.readme_path.read_text()
        original_content = content
        
        has_python_changes = any(c.file_type == "python" for c in changes)
        has_config_changes = any(c.file_type == "config" for c in changes)
        has_package_changes = any(c.file_type == "package" for c in changes)
        has_test_changes = any(c.file_type == "test" for c in changes)
        has_asset_changes = any(c.file_type == "assets" for c in changes)
        has_new_files = any(c.change_type == "added" for c in changes)
        
        if has_python_changes or has_new_files:
            features = self.parse_game_features()
            
            if features["features"]:
                new_features = "\n".join(f"- {f}" for f in features["features"])
                features_section = f"\n## Features\n\n{new_features}\n"
                
                if "## Features" not in content:
                    if "## Installation" in content:
                        content = content.replace("## Installation", f"{features_section}\n## Installation")
                    else:
                        content += features_section
            
            if features["controls"]:
                controls_section = f"\n### Controls\n\n"
                controls_section += "\n".join(f"- {c}" for c in features["controls"])
                controls_section += "\n"
                
                if "### Controls" not in content and "## Controls" not in content:
                    if "## Usage" in content:
                        content = content.replace("## Usage", f"## Usage\n{controls_section}")
                    else:
                        content += controls_section
            
            if features["difficulty_levels"]:
                diff_section = f"\n### Difficulty Levels\n\n"
                diff_section += ", ".join(features["difficulty_levels"])
                diff_section += "\n"
                
                if "### Difficulty" not in content:
                    content += diff_section
        
        if has_package_changes:
            deps = self.extract_dependencies()
            if deps:
                deps_text = ", ".join(f"`{d}`" for d in deps)
                install_section = f"\n## Requirements\n\nInstall dependencies: `{', '.join(deps)}`\n"
                
                if "## Requirements" not in content:
                    if "## Installation" in content:
                        content = content.replace("## Installation", f"{install_section}\n## Installation")
                    elif "## Features" in content:
                        content = content.replace("## Features", f"{install_section}\n## Features")
                    else:
                        content += install_section
        
        if content != original_content:
            self.readme_path.write_text(content)
            print(f"Updated README.md")
            return True
        
        print("No README.md updates needed")
        return False
    
    def update_agents_md(self, changes: List[ChangeInfo]) -> bool:
        """Regenerate AGENTS.md based on current project state."""
        features = self.parse_game_features()
        deps = self.extract_dependencies()
        
        content = """# AGENTS.md

This file provides guidelines and context for automated agents working on this project.

## Project Overview

- **Language:** Python
- **Framework:** pygame (for 2D graphics and game loop)
- **Entry Point:** `python game.py`
- **Single File Architecture:** All game logic resides in `game.py`

## Dependencies

"""
        
        if deps:
            content += "| Package | Purpose |\n| ------- | ------- |\n"
            for dep in deps:
                purpose = {
                    "pygame": "2D graphics, game loop, input handling, sound"
                }.get(dep, "Project dependency")
                content += f"| `{dep}` | {purpose} |\n"
        else:
            content += "No external dependencies detected.\n"
        
        content += """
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

"""
        
        if features["features"]:
            content += "### Core Features\n\n"
            for f in features["features"]:
                content += f"- {f}\n"
            content += "\n"
        
        if features["controls"]:
            content += "### Controls\n\n"
            for c in features["controls"]:
                content += f"- {c}\n"
            content += "\n"
        
        if features["difficulty_levels"]:
            content += "### Difficulty Levels\n\n"
            content += ", ".join(features["difficulty_levels"]) + "\n\n"
        
        content += """## Game States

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

"""

        self.agents_path.write_text(content)
        print(f"Generated {self.agents_path.name}")
        return True
    
    def run(self, base_ref: Optional[str] = None, files: Optional[List[str]] = None):
        """Run the documentation update process."""
        print("=" * 50)
        print("Documentation Update Script")
        print("=" * 50)
        
        if files:
            changes = []
            for f in files:
                change_type = "added" if Path(f).exists() else "modified"
                file_type = self._classify_file(f)
                changes.append(ChangeInfo(f, change_type, file_type))
        else:
            changes = self.get_changed_files(base_ref)
        
        if not changes:
            print("No changes detected")
            return
        
        print(f"\nDetected {len(changes)} changed file(s):")
        for c in changes:
            print(f"  [{c.change_type}] {c.file_type}: {c.path}")
        
        print()
        
        readme_updated = self.update_readme(changes)
        agents_updated = self.update_agents_md(changes)
        
        print()
        if readme_updated or agents_updated:
            print("Documentation updated successfully!")
        else:
            print("No documentation updates needed.")


def main():
    parser = argparse.ArgumentParser(description="Update documentation based on code changes")
    parser.add_argument("--base", help="Git reference to compare against (e.g., HEAD~1)")
    parser.add_argument("--files", nargs="+", help="Explicit list of files that changed")
    
    args = parser.parse_args()
    
    updater = DocumentationUpdater()
    updater.run(base_ref=args.base, files=args.files)


if __name__ == "__main__":
    main()
