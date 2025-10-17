# ASCII Dungeon Crawler

A complete dungeon crawler game using ASCII art for all graphics!

## Game Overview

Explore dangerous dungeons, fight monsters, collect treasure, and level up your character. Navigate through randomly generated rooms, defeat enemies in turn-based combat, and see how far you can progress!

## Features

- **Full ASCII Art Graphics** - Everything rendered in beautiful ASCII art
- **Turn-based Combat** - Fight Goblins, Orcs, Dragons, and Skeletons
- **Character Progression** - Level up to increase stats
- **Random Dungeon Generation** - Each room is unique
- **Treasure & Items** - Collect gold and health potions
- **Colorful Terminal Display** - ANSI colors for better visuals

## How to Play

### Starting the Game

```bash
python dungeon_crawler.py
```

### Controls

**Exploration Mode:**
- `W` or `↑` - Move up
- `S` or `↓` - Move down
- `A` or `←` - Move left
- `D` or `→` - Move right
- `P` - Use health potion
- `Q` - Quit game

**Combat Mode:**
- `A` - Attack the enemy
- `R` - Try to run away (50% chance)
- `P` - Use health potion

### Game Elements

- `@` - Your character (the hero!)
- `#` - Walls (can't pass through)
- `.` - Floor (walkable)
- `+` - Exit door (leads to next room)
- `$` - Treasure chest (collect gold)
- `!` - Health potion (restore HP)
- `G` - Goblin (enemy)
- `O` - Orc (enemy)
- `D` - Dragon (enemy)
- `S` - Skeleton (enemy)

## Gameplay Tips

1. **Explore Carefully** - Monsters are scattered throughout each room
2. **Collect Everything** - Grab all treasure and potions before exiting
3. **Use Potions Wisely** - They can save your life in tough battles
4. **Level Up** - Defeating enemies gives EXP and increases your stats
5. **Know When to Run** - Sometimes retreating is the smart choice
6. **Watch Your HP** - Keep an eye on your health bar

## Combat System

Combat is turn-based:
1. You attack or use an action
2. Enemy counterattacks (unless you ran away)
3. Repeat until victory or defeat

**Damage Calculation:**
- Your attack damage varies slightly each hit
- Enemy attacks are reduced by your defense
- Higher level enemies are tougher and hit harder

**Experience & Leveling:**
- Defeat enemies to gain EXP
- Level up to increase: HP, Attack, and Defense
- Each level requires more EXP than the last

## Monster Types

- **Goblin** - Weakest enemy, good for beginners
- **Skeleton** - Slightly tougher than goblins
- **Orc** - Strong warriors with high attack
- **Dragon** - Most powerful enemy, huge rewards

## Requirements

- Python 3.6 or higher
- Terminal with ANSI color support (most modern terminals)
- Windows, macOS, or Linux

## Technical Details

The game uses:
- `msvcrt` for Windows input handling
- `termios` and `tty` for Unix/Linux input handling
- ANSI escape codes for colors
- Random dungeon generation algorithms

## Game Over

The game ends when:
- Your HP reaches 0 (defeat)
- You press `Q` to quit

Your final stats will be displayed showing your achievements!

## Credits

Created with pure Python - no external game libraries needed!

Enjoy your adventure in the ASCII dungeons!
