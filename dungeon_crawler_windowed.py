#!/usr/bin/env python3
"""
ASCII Dungeon Crawler - Windowed Edition
A complete dungeon crawler with a dedicated game window
"""

import pygame
import random
import sys
import os
import json

# Initialize Pygame
pygame.init()

# Game constants
PLAYER_SYMBOL = '@'
WALL = '#'
FLOOR = '.'
DOOR = '+'
TREASURE = '$'
POTION = '!'
MONSTER_SYMBOLS = ['G', 'O', 'D', 'S']  # Goblin, Orc, Dragon, Skeleton

# Display settings - Will be set based on screen resolution
CELL_SIZE = 32
ROOM_WIDTH = 50
ROOM_HEIGHT = 32
SIDEBAR_WIDTH = 350
WINDOW_WIDTH = 0  # Will be set to screen width
WINDOW_HEIGHT = 0  # Will be set to screen height
FPS = 60
MOVE_DELAY = 8  # Frames between moves when holding key

# Colors (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GRAY = (40, 40, 40)
GRAY = (128, 128, 128)
RED = (220, 50, 50)
BRIGHT_RED = (255, 100, 100)
GREEN = (50, 220, 50)
DARK_GREEN = (0, 150, 0)
YELLOW = (255, 215, 0)
GOLD = (255, 200, 50)
BLUE = (100, 149, 237)
DARK_BLUE = (50, 80, 150)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
ORANGE = (255, 165, 0)
PURPLE = (138, 43, 226)

# Tile Graphics System
class TileLoader:
    """Loads and manages DCSS tile graphics"""
    def __init__(self):
        self.base_path = "dungeon-tiles/Dungeon Crawl Stone Soup Full"
        self.tiles = {}
        self.tile_size = 32  # DCSS tiles are 32x32

    def load_tile(self, relative_path):
        """Load a single tile and cache it"""
        if relative_path in self.tiles:
            return self.tiles[relative_path]

        # Normalize path separators for the current OS
        normalized_path = relative_path.replace('/', os.sep).replace('\\', os.sep)
        full_path = os.path.join(self.base_path, normalized_path)
        try:
            tile = pygame.image.load(full_path).convert_alpha()
            self.tiles[relative_path] = tile
            return tile
        except Exception as e:
            print(f"Failed to load tile: {full_path} - {e}")
            return None

    def load_and_scale(self, relative_path, size):
        """Load a tile and scale it to the specified size"""
        tile = self.load_tile(relative_path)
        if tile and size != self.tile_size:
            return pygame.transform.scale(tile, (size, size))
        return tile

    def get_scaled_tile(self, relative_path, size):
        """Get a tile scaled to the specified size (with caching)"""
        cache_key = f"{relative_path}_{size}"
        if cache_key in self.tiles:
            return self.tiles[cache_key]

        scaled = self.load_and_scale(relative_path, size)
        if scaled:
            self.tiles[cache_key] = scaled
        return scaled

# Create global tile loader
tile_loader = TileLoader()

# Tile paths for game elements
TILE_PATHS = {
    'floor': 'dungeon/floor/grey_dirt_0_new.png',
    'wall': 'dungeon/wall/brick_gray_0.png',
    'player': 'player/base/human_male.png',
    # Tier 1 - Weak enemies
    'rat': 'monster/animals/rat.png',
    'bat': 'monster/animals/bat.png',
    'goblin': 'monster/goblin_new.png',
    'jelly': 'monster/jelly.png',
    # Tier 2 - Medium enemies
    'orc': 'monster/orc_new.png',
    'hobgoblin': 'monster/hobgoblin_new.png',
    'wolf': 'monster/animals/wolf.png',
    'spider': 'monster/animals/spider.png',
    'skeleton': 'monster/undead/skeletons/skeleton_humanoid_large_new.png',
    # Tier 3 - Strong enemies
    'ogre': 'monster/ogre_new.png',
    'troll': 'monster/troll.png',
    'orc_warrior': 'monster/orc_warrior_new.png',
    # Tier 4 - Boss enemies
    'dragon': 'monster/dragons/dragon.png',
    'two_headed_ogre': 'monster/two_headed_ogre_new.png',
    # Items
    'treasure': 'item/gold/gold_pile_10.png',
    'potion': 'item/potion/ruby_new.png',
    'exit': 'dungeon/gateways/stone_stairs_down.png',
    # NPCs
    'merchant': 'player/base/dwarf_male.png',
    'quest_giver': 'player/base/elf_female.png',
    'healer': 'player/base/human_female.png'
}

# 3x3 ASCII Art Sprites
SPRITES = {
    'player': [
        [' ', '▲', ' '],
        ['<', '@', '>'],
        [' ', '║', ' ']
    ],
    'goblin': [
        [',', ' ', ','],
        ['>', 'o', '<'],
        ['/', '\\', '/']
    ],
    'orc': [
        ['_', '_', '_'],
        ['(', 'O', ')'],
        ['|', '▓', '|']
    ],
    'dragon': [
        ['/','═','\\'],
        ['╬','Ω','╬'],
        [')', '~', '(']
    ],
    'skeleton': [
        [' ', '☠', ' '],
        ['/', '│', '\\'],
        ['/', ' ', '\\']
    ],
    'treasure': [
        ['┌', '─', '┐'],
        ['│', '$', '│'],
        ['└', '─', '┘']
    ],
    'potion': [
        [' ', '┌', ' '],
        ['(', '!', ')'],
        [' ', '└', ' ']
    ],
    'exit': [
        ['╔', '═', '╗'],
        ['║', '+', '║'],
        ['╚', '═', '╝']
    ]
}

# Sprite color schemes (colors for each cell in the 3x3)
SPRITE_COLORS = {
    'player': [
        [YELLOW, YELLOW, YELLOW],
        [YELLOW, YELLOW, YELLOW],
        [YELLOW, YELLOW, YELLOW]
    ],
    'goblin': [
        [GREEN, GREEN, GREEN],
        [GREEN, RED, GREEN],
        [GREEN, GREEN, GREEN]
    ],
    'orc': [
        [ORANGE, ORANGE, ORANGE],
        [ORANGE, RED, ORANGE],
        [ORANGE, ORANGE, ORANGE]
    ],
    'dragon': [
        [RED, BRIGHT_RED, RED],
        [BRIGHT_RED, ORANGE, BRIGHT_RED],
        [RED, BRIGHT_RED, RED]
    ],
    'skeleton': [
        [WHITE, WHITE, WHITE],
        [GRAY, GRAY, GRAY],
        [GRAY, GRAY, GRAY]
    ],
    'treasure': [
        [GOLD, GOLD, GOLD],
        [GOLD, YELLOW, GOLD],
        [GOLD, GOLD, GOLD]
    ],
    'potion': [
        [GREEN, GREEN, GREEN],
        [DARK_GREEN, GREEN, DARK_GREEN],
        [GREEN, GREEN, GREEN]
    ],
    'exit': [
        [CYAN, CYAN, CYAN],
        [CYAN, MAGENTA, CYAN],
        [CYAN, CYAN, CYAN]
    ]
}

class Item:
    """Represents an equipment item"""
    def __init__(self, name, item_type, attack_bonus=0, defense_bonus=0, hp_bonus=0, sprite_path=None):
        self.name = name
        self.type = item_type  # 'helmet', 'shoulders', 'chest', 'gloves', 'legs', 'boots', 'weapon', 'shield'
        self.attack_bonus = attack_bonus
        self.defense_bonus = defense_bonus
        self.hp_bonus = hp_bonus
        self.sprite_path = sprite_path  # Path to equipment sprite for player rendering

    def get_description(self):
        """Returns a description of the item's stats"""
        parts = []
        if self.attack_bonus > 0:
            parts.append(f"+{self.attack_bonus} ATK")
        if self.defense_bonus > 0:
            parts.append(f"+{self.defense_bonus} DEF")
        if self.hp_bonus > 0:
            parts.append(f"+{self.hp_bonus} HP")
        return ', '.join(parts) if parts else "No bonuses"

class Player:
    def __init__(self, character_class='warrior'):
        self.x = 0
        self.y = 0
        # Smooth movement interpolation
        self.display_x = 0.0
        self.display_y = 0.0
        self.interpolation_speed = 0.3  # How fast to interpolate (0-1, higher = faster)

        # Walking animation (bobbing effect)
        self.walk_cycle = 0.0  # Animation cycle counter
        self.is_moving = False  # Track if player is currently moving
        self.walk_bob_speed = 0.3  # How fast the bob cycles
        self.walk_bob_amount = 2  # Pixels to bob up and down

        self.character_class = character_class

        # Class-specific base stats
        class_stats = {
            'warrior': {
                'hp': 120,
                'attack': 12,
                'defense': 8,
                'speed_mult': 1.0,
                'description': 'Balanced fighter with high HP and defense'
            },
            'rogue': {
                'hp': 80,
                'attack': 15,
                'defense': 3,
                'speed_mult': 1.3,
                'description': 'Fast and deadly, low defense but high damage'
            },
            'tank': {
                'hp': 150,
                'attack': 8,
                'defense': 12,
                'speed_mult': 0.8,
                'description': 'Maximum HP and defense, slower movement'
            },
            'berserker': {
                'hp': 100,
                'attack': 18,
                'defense': 2,
                'speed_mult': 1.2,
                'description': 'Glass cannon - devastating attacks but fragile'
            }
        }

        stats = class_stats.get(character_class, class_stats['warrior'])
        self.base_hp = stats['hp']
        self.hp = stats['hp']
        self.max_hp = stats['hp']
        self.base_attack = stats['attack']
        self.attack = stats['attack']
        self.base_defense = stats['defense']
        self.defense = stats['defense']
        self.speed_multiplier = stats['speed_mult']

        self.gold = 0
        self.level = 1
        self.exp = 0
        self.exp_to_level = 100
        self.potions = 3

        # Equipment slots
        self.equipment = {
            'helmet': None,
            'shoulders': None,
            'chest': None,
            'gloves': None,
            'legs': None,
            'boots': None,
            'weapon': None,
            'shield': None
        }

        # Inventory (backpack)
        self.inventory = []
        self.max_inventory_size = 20

        # Quest tracking
        self.active_quests = []
        self.completed_quests = []
        self.kill_count = 0  # Track total kills for quests

        # Action Point Combat System
        self.base_ap = 5  # Base action points per turn
        self.current_ap = 5  # Available AP this turn
        self.reserved_ap = 0  # Banked AP from previous turn
        self.ap_attack = 0  # AP allocated to attack this turn
        self.ap_defense = 0  # AP allocated to defense this turn
        self.ap_reserve = 0  # AP to reserve for next turn

        # Class-specific AP modifiers
        self.attack_multiplier = 1.0  # Damage per attack AP
        self.defense_multiplier = 1.0  # Damage blocked per defense AP
        self._setup_class_ap_bonuses()

        # Give player class-specific starting equipment
        self._setup_starting_equipment()

    def _setup_class_ap_bonuses(self):
        """Set up class-specific AP bonuses and multipliers"""
        if self.character_class == 'warrior':
            self.base_ap = 5
            self.attack_multiplier = 1.0
            self.defense_multiplier = 1.5  # Warriors are better at defense
        elif self.character_class == 'rogue':
            self.base_ap = 6  # Rogues get more AP
            self.attack_multiplier = 1.2  # Rogues hit harder
            self.defense_multiplier = 0.8  # But defend less
        elif self.character_class == 'tank':
            self.base_ap = 4  # Tanks are slower
            self.attack_multiplier = 0.8  # Weaker attacks
            self.defense_multiplier = 2.0  # Excellent defense
        elif self.character_class == 'berserker':
            self.base_ap = 5
            self.attack_multiplier = 1.3  # High damage
            self.defense_multiplier = 0.7  # Poor defense

    def _setup_starting_equipment(self):
        """Set up class-specific starting equipment"""
        if self.character_class == 'warrior':
            # Warrior: Sword and chain armor
            self.inventory.append(Item("Sturdy Sword", "weapon", attack_bonus=5, defense_bonus=0, hp_bonus=0,
                                      sprite_path='player/hand_right/short_sword_2.png'))
            self.inventory.append(Item("Sturdy Chainmail", "chest", attack_bonus=0, defense_bonus=4, hp_bonus=10,
                                      sprite_path='player/body/chainmail.png'))
            self.inventory.append(Item("Sturdy Shield", "shield", attack_bonus=0, defense_bonus=3, hp_bonus=8,
                                      sprite_path='player/hand_left/buckler_green.png'))

        elif self.character_class == 'rogue':
            # Rogue: Dual daggers and leather armor
            self.inventory.append(Item("Fine Dagger", "weapon", attack_bonus=7, defense_bonus=0, hp_bonus=0,
                                      sprite_path='player/hand_right/dagger_slant.png'))
            self.inventory.append(Item("Worn Leather", "chest", attack_bonus=0, defense_bonus=2, hp_bonus=5,
                                      sprite_path='player/body/leather_red.png'))
            self.inventory.append(Item("Worn Gloves", "gloves", attack_bonus=2, defense_bonus=1, hp_bonus=2,
                                      sprite_path='player/gloves/glove_red.png'))

        elif self.character_class == 'tank':
            # Tank: Heavy armor and shield
            self.inventory.append(Item("Sturdy Mace", "weapon", attack_bonus=4, defense_bonus=0, hp_bonus=0,
                                      sprite_path='player/hand_right/hammer_2_new.png'))
            self.inventory.append(Item("Fine Plate Armor", "chest", attack_bonus=0, defense_bonus=6, hp_bonus=20,
                                      sprite_path='player/body/plate_black.png'))
            self.inventory.append(Item("Fine Shield", "shield", attack_bonus=0, defense_bonus=5, hp_bonus=15,
                                      sprite_path='player/hand_left/lshield_gold.png'))
            self.inventory.append(Item("Sturdy Helm", "helmet", attack_bonus=0, defense_bonus=3, hp_bonus=8,
                                      sprite_path='player/head/brown_gold.png'))

        elif self.character_class == 'berserker':
            # Berserker: Two-handed weapon, minimal armor
            self.inventory.append(Item("Fine Greatsword", "weapon", attack_bonus=10, defense_bonus=0, hp_bonus=0,
                                      sprite_path='player/hand_right/great_sword_2_new.png'))
            self.inventory.append(Item("Rusty Shirt", "chest", attack_bonus=0, defense_bonus=1, hp_bonus=3,
                                      sprite_path='player/body/belt_1.png'))

    def take_damage(self, damage):
        actual_damage = max(1, damage - self.defense)
        self.hp -= actual_damage
        return actual_damage

    def heal(self, amount):
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp

    def reset_ap_for_turn(self):
        """Reset AP at the start of a new combat turn"""
        self.current_ap = self.base_ap + self.reserved_ap
        self.reserved_ap = 0
        self.ap_attack = 0
        self.ap_defense = 0
        self.ap_reserve = 0

    def allocate_ap(self, attack=0, defense=0, reserve=0):
        """Allocate action points for this turn"""
        total = attack + defense + reserve
        if total <= self.current_ap:
            self.ap_attack = attack
            self.ap_defense = defense
            self.ap_reserve = reserve
            return True
        return False

    def get_attack_damage(self):
        """Calculate total attack damage based on AP allocation"""
        base_damage = self.ap_attack * self.attack
        return int(base_damage * self.attack_multiplier)

    def get_defense_value(self):
        """Calculate total defense value based on AP allocation"""
        base_defense = self.ap_defense * self.defense
        return int(base_defense * self.defense_multiplier)

    def finalize_turn(self):
        """End turn and bank reserved AP"""
        self.reserved_ap = min(10, self.ap_reserve)  # Max 10 reserved AP

    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_level:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.exp = 0
        self.exp_to_level = int(self.exp_to_level * 1.5)
        self.base_hp += 20
        self.base_attack += 5
        self.base_defense += 2
        self.recalculate_stats()
        self.hp = self.max_hp  # Heal to full on level up
        return True

    def recalculate_stats(self):
        """Recalculate stats based on equipment"""
        # Start with base stats
        total_attack = self.base_attack
        total_defense = self.base_defense
        total_hp_bonus = 0

        # Add equipment bonuses
        for slot, item in self.equipment.items():
            if item:
                total_attack += item.attack_bonus
                total_defense += item.defense_bonus
                total_hp_bonus += item.hp_bonus

        # Update current stats
        self.attack = total_attack
        self.defense = total_defense
        old_max_hp = self.max_hp
        self.max_hp = self.base_hp + total_hp_bonus

        # Adjust current HP proportionally if max HP changed
        if old_max_hp > 0:
            hp_ratio = self.hp / old_max_hp
            self.hp = int(self.max_hp * hp_ratio)
        else:
            self.hp = self.max_hp

    def equip_item(self, item):
        """Equip an item from inventory"""
        if item.type not in self.equipment:
            return False

        # Unequip current item in that slot if any
        old_item = self.equipment[item.type]
        if old_item:
            self.inventory.append(old_item)

        # Remove from inventory and equip
        if item in self.inventory:
            self.inventory.remove(item)

        self.equipment[item.type] = item
        self.recalculate_stats()
        return True

    def unequip_item(self, slot):
        """Unequip an item and put it in inventory"""
        if slot not in self.equipment or not self.equipment[slot]:
            return False

        if len(self.inventory) >= self.max_inventory_size:
            return False  # Inventory full

        item = self.equipment[slot]
        self.equipment[slot] = None
        self.inventory.append(item)
        self.recalculate_stats()
        return True

    def add_to_inventory(self, item):
        """Add an item to inventory"""
        if len(self.inventory) < self.max_inventory_size:
            self.inventory.append(item)
            return True
        return False

# Quest system
class Quest:
    """Represents a quest that can be completed"""
    def __init__(self, quest_type, description, goal, reward_gold, reward_exp, reward_item=None):
        self.type = quest_type  # 'kill', 'collect_gold', 'reach_room', 'boss'
        self.description = description
        self.goal = goal  # Target number (kills, gold, room number)
        self.progress = 0
        self.completed = False
        self.reward_gold = reward_gold
        self.reward_exp = reward_exp
        self.reward_item = reward_item

    def update_progress(self, amount):
        """Update quest progress"""
        if not self.completed:
            self.progress += amount
            if self.progress >= self.goal:
                self.completed = True
                return True
        return False

    def get_progress_text(self):
        """Get progress as text"""
        return f"{self.progress}/{self.goal}"

# NPC system
class NPC:
    """Represents a non-player character"""
    def __init__(self, npc_type, name, x, y):
        self.type = npc_type  # 'merchant', 'quest_giver', 'healer'
        self.name = name
        self.x = x
        self.y = y
        self.dialogue = []
        self.quest = None
        self.has_talked = False

        # Set NPC-specific properties
        if npc_type == 'merchant':
            self.dialogue = [
                f"Greetings, traveler! I'm {name}, a humble merchant.",
                "I buy and sell wares. (Feature coming soon!)"
            ]
        elif npc_type == 'quest_giver':
            self.dialogue = [
                f"Ho there! I'm {name}.",
                "I have a task that needs doing. Will you help?"
            ]
        elif npc_type == 'healer':
            self.dialogue = [
                f"Blessings upon you. I am {name}, a healer.",
                "For 50 gold, I can restore your health fully."
            ]

# Loot generation system
EQUIPMENT_PREFIXES = ['Rusty', 'Worn', 'Sturdy', 'Fine', 'Superior', 'Exceptional', 'Legendary']
EQUIPMENT_TYPES = {
    'helmet': ['Cap', 'Helmet', 'Helm', 'Crown'],
    'shoulders': ['Pads', 'Pauldrons', 'Spaulders', 'Mantle'],
    'chest': ['Shirt', 'Vest', 'Armor', 'Plate'],
    'gloves': ['Gloves', 'Gauntlets', 'Handguards', 'Grips'],
    'legs': ['Pants', 'Greaves', 'Leggings', 'Cuisses'],
    'boots': ['Shoes', 'Boots', 'Sabatons', 'Treads'],
    'weapon': ['Dagger', 'Sword', 'Axe', 'Mace', 'Greatsword'],
    'shield': ['Buckler', 'Shield', 'Tower Shield', 'Aegis']
}

# Equipment sprite paths by quality level (0-6)
EQUIPMENT_SPRITES = {
    'helmet': [
        'player/head/cap_black_1.png',  # 0: Rusty
        'player/head/cap_blue.png',  # 1: Worn
        'player/head/chain.png',  # 2: Sturdy
        'player/head/brown_gold.png',  # 3: Fine
        'player/head/helm_plated_2.png',  # 4: Superior
        'player/head/full_gold.png',  # 5: Exceptional
        'player/head/art_dragonhelm.png'  # 6: Legendary
    ],
    'shoulders': [
        'player/cloak/black.png',  # 0: Rusty
        'player/cloak/blue.png',  # 1: Worn
        'player/cloak/green.png',  # 2: Sturdy
        'player/cloak/red.png',  # 3: Fine
        'player/cloak/yellow.png',  # 4: Superior
        'player/cloak/white.png',  # 5: Exceptional
        'player/cloak/gold.png'  # 6: Legendary
    ],
    'chest': [
        'player/body/animal_skin.png',  # 0: Rusty
        'player/body/belt_1.png',  # 1: Worn
        'player/body/leather_red.png',  # 2: Sturdy
        'player/body/chainmail.png',  # 3: Fine
        'player/body/plate_black.png',  # 4: Superior
        'player/body/bplate_metal_1.png',  # 5: Exceptional
        'player/body/bplate_silver_3.png'  # 6: Legendary
    ],
    'gloves': [
        'player/gloves/glove_brown.png',  # 0: Rusty
        'player/gloves/glove_grayfist.png',  # 1: Worn
        'player/gloves/glove_red.png',  # 2: Sturdy
        'player/gloves/glove_black.png',  # 3: Fine
        'player/gloves/gauntlets_blue.png',  # 4: Superior
        'player/gloves/glove_purple.png',  # 5: Exceptional
        'player/gloves/gauntlets_gold.png'  # 6: Legendary
    ],
    'legs': [
        'player/legs/leg_pants_brown.png',  # 0: Rusty
        'player/legs/leg_pants_short_gray.png',  # 1: Worn
        'player/legs/leg_metal_gray.png',  # 2: Sturdy
        'player/legs/leg_plate_blue.png',  # 3: Fine
        'player/legs/leg_plate_black.png',  # 4: Superior
        'player/legs/leg_plate_green.png',  # 5: Exceptional
        'player/legs/leg_plate_silver_2.png'  # 6: Legendary
    ],
    'boots': [
        'player/boots/short_brown.png',  # 0: Rusty
        'player/boots/short_brown_2.png',  # 1: Worn
        'player/boots/middle_brown.png',  # 2: Sturdy
        'player/boots/middle_blue.png',  # 3: Fine
        'player/boots/middle_green.png',  # 4: Superior
        'player/boots/short_red.png',  # 5: Exceptional
        'player/boots/blue_gold.png'  # 6: Legendary
    ],
    'weapon': [
        'player/hand_right/dagger.png',  # 0: Rusty
        'player/hand_right/dagger_slant.png',  # 1: Worn
        'player/hand_right/short_sword_2.png',  # 2: Sturdy
        'player/hand_right/long_sword.png',  # 3: Fine
        'player/hand_right/great_sword.png',  # 4: Superior
        'player/hand_right/blessed_blade.png',  # 5: Exceptional
        'player/hand_right/greatsword_flaming_new.png'  # 6: Legendary
    ],
    'shield': [
        'player/hand_left/buckler_rb.png',  # 0: Rusty
        'player/hand_left/buckler_round_2.png',  # 1: Worn
        'player/hand_left/buckler_green.png',  # 2: Sturdy
        'player/hand_left/lshield_gold.png',  # 3: Fine
        'player/hand_left/lshield_green.png',  # 4: Superior
        'player/hand_left/lshield_quartered.png',  # 5: Exceptional
        'player/hand_left/shield_long_red.png'  # 6: Legendary
    ]
}

def generate_loot_item(room_level, enemy_tier):
    """Generate a random equipment item based on room level and enemy tier"""
    # Determine quality based on room level and tier
    tier_multiplier = {'tier1': 1.0, 'tier2': 1.5, 'tier3': 2.0, 'tier4': 3.0}.get(enemy_tier, 1.0)
    quality = min(6, int((room_level * tier_multiplier) / 3))  # 0-6 for prefix index

    # Random equipment slot
    slot = random.choice(list(EQUIPMENT_TYPES.keys()))
    base_name = random.choice(EQUIPMENT_TYPES[slot])
    prefix = EQUIPMENT_PREFIXES[quality]
    item_name = f"{prefix} {base_name}"

    # Get sprite path based on slot and quality
    sprite_path = EQUIPMENT_SPRITES[slot][quality]

    # Calculate stats based on quality and slot
    if slot == 'weapon':
        attack_bonus = random.randint(2 + quality * 2, 4 + quality * 3)
        defense_bonus = 0
        hp_bonus = 0
    elif slot == 'shield':
        attack_bonus = 0
        defense_bonus = random.randint(2 + quality * 2, 4 + quality * 3)
        hp_bonus = random.randint(5 + quality * 3, 10 + quality * 5)
    elif slot == 'chest':
        attack_bonus = 0
        defense_bonus = random.randint(3 + quality * 2, 5 + quality * 3)
        hp_bonus = random.randint(10 + quality * 5, 15 + quality * 7)
    elif slot in ['helmet', 'shoulders', 'legs', 'boots']:
        attack_bonus = 0
        defense_bonus = random.randint(1 + quality, 3 + quality * 2)
        hp_bonus = random.randint(3 + quality * 2, 8 + quality * 4)
    else:  # gloves
        attack_bonus = random.randint(1 + quality, 2 + quality * 2)
        defense_bonus = random.randint(1 + quality, 2 + quality * 2)
        hp_bonus = random.randint(2 + quality, 5 + quality * 3)

    return Item(item_name, slot, attack_bonus, defense_bonus, hp_bonus, sprite_path)

# Enemy tier definitions with balanced stats
ENEMY_TIERS = {
    # Tier 1: Weak, common enemies (60% early game)
    # Speeds reduced by 25% for better balance
    'tier1': {
        'rat': {'name': 'Rat', 'hp': 15, 'attack': 3, 'exp': 10, 'gold': (2, 5), 'speed': 0.9},
        'bat': {'name': 'Bat', 'hp': 12, 'attack': 4, 'exp': 12, 'gold': (2, 6), 'speed': 0.98},
        'goblin': {'name': 'Goblin', 'hp': 25, 'attack': 6, 'exp': 20, 'gold': (5, 12), 'speed': 0.75},
        'jelly': {'name': 'Jelly', 'hp': 20, 'attack': 5, 'exp': 15, 'gold': (3, 8), 'speed': 0.6},
    },
    # Tier 2: Medium enemies (30% spawn)
    'tier2': {
        'orc': {'name': 'Orc', 'hp': 45, 'attack': 10, 'exp': 35, 'gold': (10, 20), 'speed': 0.75},
        'hobgoblin': {'name': 'Hobgoblin', 'hp': 40, 'attack': 9, 'exp': 30, 'gold': (8, 18), 'speed': 0.75},
        'wolf': {'name': 'Wolf', 'hp': 35, 'attack': 11, 'exp': 32, 'gold': (6, 15), 'speed': 0.9},
        'spider': {'name': 'Spider', 'hp': 30, 'attack': 12, 'exp': 28, 'gold': (5, 12), 'speed': 0.83},
        'skeleton': {'name': 'Skeleton', 'hp': 38, 'attack': 10, 'exp': 30, 'gold': (7, 16), 'speed': 0.68},
    },
    # Tier 3: Strong enemies (10% spawn, more common later)
    'tier3': {
        'ogre': {'name': 'Ogre', 'hp': 80, 'attack': 18, 'exp': 70, 'gold': (25, 45), 'speed': 0.68},
        'troll': {'name': 'Troll', 'hp': 90, 'attack': 20, 'exp': 80, 'gold': (30, 50), 'speed': 0.6},
        'orc_warrior': {'name': 'Orc Warrior', 'hp': 70, 'attack': 16, 'exp': 65, 'gold': (20, 40), 'speed': 0.75},
    },
    # Tier 4: Boss-level (rare, late game only)
    'tier4': {
        'dragon': {'name': 'Dragon', 'hp': 150, 'attack': 28, 'exp': 200, 'gold': (80, 150), 'speed': 0.75},
        'two_headed_ogre': {'name': 'Two-Headed Ogre', 'hp': 120, 'attack': 24, 'exp': 150, 'gold': (60, 100), 'speed': 0.68},
    }
}

class Monster:
    def __init__(self, monster_type, level):
        self.type = monster_type
        self.level = level
        self.state = 'sleeping'  # sleeping, active, pursuing
        self.move_cooldown = 0
        self.last_player_pos = None
        self.detection_range = 8
        self.give_up_distance = 15
        self.home_x = 0  # Set when spawned
        self.home_y = 0
        self.awareness_timer = 0  # Frames until enemy starts pursuing
        self.awareness_delay = 60  # 1 second at 60 FPS
        # Smooth movement interpolation
        self.display_x = 0.0
        self.display_y = 0.0
        self.interpolation_speed = 0.25

        # Find stats from tier definitions and store tier
        stats = None
        self.tier = 'tier1'  # Default tier
        for tier_name, tier_data in ENEMY_TIERS.items():
            if monster_type in tier_data:
                stats = tier_data[monster_type]
                self.tier = tier_name
                break

        if not stats:
            # Fallback for old monster types
            stats = {'name': 'Unknown', 'hp': 30, 'attack': 8, 'exp': 20, 'gold': (5, 15), 'speed': 1.0}

        self.name = stats['name']
        self.base_hp = stats['hp']
        self.hp = self.base_hp + (level * 8)  # Scale with room level
        self.max_hp = self.hp
        self.base_attack = stats['attack']
        self.attack = self.base_attack + (level * 2)
        self.exp_reward = stats['exp'] + (level * 5)
        gold_range = stats['gold']
        self.gold_reward = random.randint(gold_range[0], gold_range[1]) + (level * 2)
        self.speed = stats['speed']  # Movement speed multiplier
        self.move_delay = max(4, int(8 / self.speed))  # Frames between moves

        # Action Point Combat System
        self.base_ap = 4  # Base AP for monsters
        self.current_ap = 4
        self.reserved_ap = 0
        self.ap_attack = 0
        self.ap_defense = 0
        self.ap_reserve = 0
        self.attack_multiplier = 1.0
        self.defense_multiplier = 1.0
        self.ai_strategy = 'balanced'  # AI behavior pattern
        self._setup_ai_strategy()

    def _setup_ai_strategy(self):
        """Set up AI combat strategy based on monster tier"""
        if self.tier == 'tier1':
            self.ai_strategy = 'aggressive'  # Goblins attack more
        elif self.tier == 'tier2':
            self.ai_strategy = 'balanced'  # Orcs are balanced
        elif self.tier == 'tier3':
            self.ai_strategy = 'defensive'  # Skeletons defend more
        elif self.tier == 'tier4':
            self.ai_strategy = 'strategic'  # Dragons bank AP for big moves

    def reset_ap_for_turn(self):
        """Reset AP at the start of a new combat turn"""
        self.current_ap = self.base_ap + self.reserved_ap
        self.reserved_ap = 0
        self.ap_attack = 0
        self.ap_defense = 0
        self.ap_reserve = 0

    def allocate_ap_ai(self, player_hp_percent, my_hp_percent):
        """AI decides how to allocate AP based on strategy and situation"""
        import random

        if self.ai_strategy == 'aggressive':
            # 60% attack, 25% defense, 15% reserve
            attack_ratio = 0.6 + random.uniform(-0.1, 0.1)
            defense_ratio = 0.25
        elif self.ai_strategy == 'balanced':
            # 45% attack, 40% defense, 15% reserve
            attack_ratio = 0.45
            defense_ratio = 0.40
        elif self.ai_strategy == 'defensive':
            # 30% attack, 55% defense, 15% reserve
            attack_ratio = 0.30
            defense_ratio = 0.55
        elif self.ai_strategy == 'strategic':
            # Dragons: Build up reserves then unleash
            if self.reserved_ap >= 6:
                attack_ratio = 0.80  # Big attack with stored AP
                defense_ratio = 0.20
            else:
                attack_ratio = 0.20  # Bank AP
                defense_ratio = 0.20
        else:
            attack_ratio = 0.45
            defense_ratio = 0.40

        # Adjust based on health
        if my_hp_percent < 0.3:
            # Low health = more defensive
            defense_ratio += 0.2
            attack_ratio -= 0.2

        # Allocate AP
        attack_ap = max(0, int(self.current_ap * attack_ratio))
        defense_ap = max(0, int(self.current_ap * defense_ratio))
        reserve_ap = self.current_ap - attack_ap - defense_ap

        self.ap_attack = attack_ap
        self.ap_defense = defense_ap
        self.ap_reserve = reserve_ap

    def get_attack_damage(self):
        """Calculate total attack damage based on AP allocation"""
        base_damage = self.ap_attack * self.attack
        return int(base_damage * self.attack_multiplier)

    def get_defense_value(self):
        """Calculate total defense value based on AP allocation"""
        # Monsters use attack stat for defense calculation too
        base_defense = self.ap_defense * (self.attack // 2)
        return int(base_defense * self.defense_multiplier)

    def finalize_turn(self):
        """End turn and bank reserved AP"""
        self.reserved_ap = min(10, self.ap_reserve)

    def take_damage(self, damage):
        self.hp -= damage
        return damage

    def is_alive(self):
        return self.hp > 0

    def wake_up(self):
        """Transition from sleeping to active state"""
        if self.state == 'sleeping':
            self.state = 'active'

    def start_pursuing(self):
        """Start actively chasing the player"""
        self.state = 'pursuing'

    def return_to_sleep(self):
        """Go back to sleep when player is far away"""
        self.state = 'sleeping'

    def update(self, player_x, player_y, current_x, current_y):
        """Update monster AI state based on player position"""
        # Calculate distance to player from current position
        distance = abs(player_x - current_x) + abs(player_y - current_y)

        if self.state == 'sleeping':
            # Check if player is within detection range
            if distance <= self.detection_range:
                self.wake_up()
                # Start awareness timer instead of immediate pursuit
                if self.awareness_timer == 0:
                    self.awareness_timer = self.awareness_delay
            else:
                # Reset awareness timer if player leaves range
                self.awareness_timer = 0
        elif self.state == 'active':
            # Count down awareness timer
            if self.awareness_timer > 0:
                self.awareness_timer -= 1
            else:
                # Timer expired, start pursuing
                self.start_pursuing()
        elif self.state == 'pursuing':
            # Check if player is too far away
            if distance > self.give_up_distance:
                self.return_to_sleep()
                self.awareness_timer = 0  # Reset timer

    def get_move_towards(self, target_x, target_y, current_x, current_y, current_room):
        """Calculate next move towards target using simple pathfinding"""
        # Check if it's time to move (based on speed)
        if self.move_cooldown > 0:
            self.move_cooldown -= 1
            return current_x, current_y

        # Reset cooldown
        self.move_cooldown = self.move_delay

        # Calculate direction to target
        dx = target_x - current_x
        dy = target_y - current_y

        # Try to move towards target (prioritize larger axis)
        move_x, move_y = 0, 0
        if abs(dx) > abs(dy):
            move_x = 1 if dx > 0 else -1
        else:
            move_y = 1 if dy > 0 else -1

        # Try primary direction
        new_x = current_x + move_x
        new_y = current_y + move_y
        if current_room.is_walkable(new_x, new_y) and not current_room.is_occupied(new_x, new_y):
            return new_x, new_y

        # Try alternate direction
        if move_x != 0:
            move_x = 0
            move_y = 1 if dy > 0 else -1
        else:
            move_y = 0
            move_x = 1 if dx > 0 else -1

        new_x = current_x + move_x
        new_y = current_y + move_y
        if current_room.is_walkable(new_x, new_y) and not current_room.is_occupied(new_x, new_y):
            return new_x, new_y

        # Can't move, stay in place
        return current_x, current_y

class Room:
    def __init__(self, width=ROOM_WIDTH, height=ROOM_HEIGHT, room_number=1):
        self.width = width
        self.height = height
        self.room_number = room_number
        self.map = [[WALL for _ in range(width)] for _ in range(height)]
        self.monsters = []
        self.treasures = []
        self.potions = []
        self.npcs = []
        self.exit_pos = None
        self.rooms = []

        # Fog of war tracking
        self.explored = [[False for _ in range(width)] for _ in range(height)]
        self.visible = [[False for _ in range(width)] for _ in range(height)]

        self.generate_room()

    def generate_room(self):
        # Generate rooms and corridors dungeon
        self.rooms = []
        num_rooms = random.randint(6, 10)

        # Try to place rooms
        for _ in range(num_rooms * 2):  # More attempts
            room_width = random.randint(5, 12)
            room_height = random.randint(5, 10)
            x = random.randint(1, self.width - room_width - 1)
            y = random.randint(1, self.height - room_height - 1)

            new_room = {'x': x, 'y': y, 'width': room_width, 'height': room_height}

            # Check if room overlaps with existing rooms
            overlaps = False
            for other_room in self.rooms:
                if self.rooms_overlap(new_room, other_room):
                    overlaps = True
                    break

            if not overlaps:
                self.carve_room(new_room)

                # Connect to previous room with corridor
                if self.rooms:
                    prev_room = self.rooms[-1]
                    self.create_corridor(prev_room, new_room)

                self.rooms.append(new_room)

            if len(self.rooms) >= num_rooms:
                break

        # Add some random extra corridors for loops
        if len(self.rooms) > 3:
            for _ in range(random.randint(1, 3)):
                room1 = random.choice(self.rooms)
                room2 = random.choice(self.rooms)
                if room1 != room2:
                    self.create_corridor(room1, room2)

        # Add decorative walls within rooms
        for room in self.rooms:
            if random.random() < 0.4 and room['width'] > 6 and room['height'] > 6:
                # Add pillars or small walls
                for _ in range(random.randint(1, 3)):
                    px = room['x'] + random.randint(2, room['width'] - 3)
                    py = room['y'] + random.randint(2, room['height'] - 3)
                    if self.map[py][px] == FLOOR:
                        self.map[py][px] = WALL

        # Place exit in the furthest room from start
        if self.rooms:
            last_room = self.rooms[-1]
            self.exit_pos = (
                last_room['x'] + last_room['width'] // 2,
                last_room['y'] + last_room['height'] // 2
            )

        # Add monsters in rooms (more of them)
        num_monsters = random.randint(8, 15)
        for _ in range(num_monsters):
            self.add_random_item('monster', self.room_number)

        # Add treasure
        num_treasure = random.randint(5, 10)
        for _ in range(num_treasure):
            self.add_random_item('treasure', self.room_number)

        # Add potions
        num_potions = random.randint(3, 6)
        for _ in range(num_potions):
            self.add_random_item('potion', self.room_number)

        # Add NPCs (1-2 per room, not in every room)
        if random.random() < 0.4:  # 40% chance of NPC spawn
            num_npcs = random.randint(1, 2)
            for _ in range(num_npcs):
                self.add_random_item('npc', self.room_number)

    def rooms_overlap(self, room1, room2):
        return (room1['x'] < room2['x'] + room2['width'] + 1 and
                room1['x'] + room1['width'] + 1 > room2['x'] and
                room1['y'] < room2['y'] + room2['height'] + 1 and
                room1['y'] + room1['height'] + 1 > room2['y'])

    def carve_room(self, room):
        for y in range(room['y'], room['y'] + room['height']):
            for x in range(room['x'], room['x'] + room['width']):
                if 0 < x < self.width - 1 and 0 < y < self.height - 1:
                    self.map[y][x] = FLOOR

    def create_corridor(self, room1, room2):
        # Get centers of rooms
        x1 = room1['x'] + room1['width'] // 2
        y1 = room1['y'] + room1['height'] // 2
        x2 = room2['x'] + room2['width'] // 2
        y2 = room2['y'] + room2['height'] // 2

        # Randomly choose L-shape direction
        if random.random() < 0.5:
            # Horizontal then vertical
            self.carve_h_corridor(x1, x2, y1)
            self.carve_v_corridor(y1, y2, x2)
        else:
            # Vertical then horizontal
            self.carve_v_corridor(y1, y2, x1)
            self.carve_h_corridor(x1, x2, y2)

    def carve_h_corridor(self, x1, x2, y):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 < x < self.width - 1 and 0 < y < self.height - 1:
                self.map[y][x] = FLOOR
                # Widen corridor randomly
                if random.random() < 0.3 and 0 < y - 1 < self.height - 1:
                    self.map[y - 1][x] = FLOOR
                if random.random() < 0.3 and 0 < y + 1 < self.height - 1:
                    self.map[y + 1][x] = FLOOR

    def carve_v_corridor(self, y1, y2, x):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 < x < self.width - 1 and 0 < y < self.height - 1:
                self.map[y][x] = FLOOR
                # Widen corridor randomly
                if random.random() < 0.3 and 0 < x - 1 < self.width - 1:
                    self.map[y][x - 1] = FLOOR
                if random.random() < 0.3 and 0 < x + 1 < self.width - 1:
                    self.map[y][x + 1] = FLOOR

    def add_random_item(self, item_type, room_number=1):
        max_attempts = 200
        for _ in range(max_attempts):
            # Prefer placing in rooms
            if self.rooms and random.random() < 0.7:
                room = random.choice(self.rooms)
                x = random.randint(room['x'] + 1, room['x'] + room['width'] - 2)
                y = random.randint(room['y'] + 1, room['y'] + room['height'] - 2)
            else:
                x = random.randint(2, self.width - 3)
                y = random.randint(2, self.height - 3)

            if self.map[y][x] == FLOOR and not self.is_occupied(x, y):
                if item_type == 'monster':
                    # Smart tier-based spawning
                    monster_type = self.select_monster_by_tier(room_number)
                    self.monsters.append({'x': x, 'y': y, 'type': monster_type, 'instance': None})
                elif item_type == 'treasure':
                    self.treasures.append({'x': x, 'y': y})
                elif item_type == 'potion':
                    self.potions.append({'x': x, 'y': y})
                elif item_type == 'npc':
                    # Randomly choose NPC type
                    npc_type = random.choice(['merchant', 'quest_giver', 'healer'])
                    npc_names = {
                        'merchant': ['Gorin', 'Thrain', 'Borin', 'Dwalin'],
                        'quest_giver': ['Elara', 'Lyra', 'Seraphina', 'Aeliana'],
                        'healer': ['Sister Helena', 'Brother Marcus', 'Priestess Anna', 'Cleric John']
                    }
                    name = random.choice(npc_names[npc_type])
                    npc = NPC(npc_type, name, x, y)
                    self.npcs.append(npc)
                return True
        return False

    def select_monster_by_tier(self, room_number):
        """Select a monster based on room difficulty using weighted random selection"""
        # Calculate tier weights based on room number
        # Early game: favor tier 1, late game: introduce higher tiers

        # Base weights
        tier1_weight = max(10, 70 - (room_number * 5))  # Starts at 70%, decreases
        tier2_weight = min(60, 20 + (room_number * 3))  # Starts at 20%, increases
        tier3_weight = min(25, max(0, (room_number - 3) * 4))  # Starts at room 3
        tier4_weight = max(0, (room_number - 5) * 2)  # Only after room 5

        # Normalize weights
        total_weight = tier1_weight + tier2_weight + tier3_weight + tier4_weight
        if total_weight == 0:
            total_weight = 1

        # Random selection
        roll = random.random() * total_weight

        if roll < tier1_weight:
            return random.choice(list(ENEMY_TIERS['tier1'].keys()))
        elif roll < tier1_weight + tier2_weight:
            return random.choice(list(ENEMY_TIERS['tier2'].keys()))
        elif roll < tier1_weight + tier2_weight + tier3_weight:
            return random.choice(list(ENEMY_TIERS['tier3'].keys()))
        else:
            return random.choice(list(ENEMY_TIERS['tier4'].keys()))

    def is_occupied(self, x, y):
        if (x, y) == self.exit_pos:
            return True
        for monster in self.monsters:
            if monster['x'] == x and monster['y'] == y:
                return True
        for treasure in self.treasures:
            if treasure['x'] == x and treasure['y'] == y:
                return True
        for potion in self.potions:
            if potion['x'] == x and potion['y'] == y:
                return True
        for npc in self.npcs:
            if npc.x == x and npc.y == y:
                return True
        return False

    def is_walkable(self, x, y):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        return self.map[y][x] != WALL

    def get_monster_at(self, x, y):
        for monster in self.monsters:
            if monster['x'] == x and monster['y'] == y:
                return monster
        return None

    def remove_monster(self, monster):
        if monster in self.monsters:
            self.monsters.remove(monster)

    def get_treasure_at(self, x, y):
        for treasure in self.treasures:
            if treasure['x'] == x and treasure['y'] == y:
                return treasure
        return None

    def remove_treasure(self, treasure):
        if treasure in self.treasures:
            self.treasures.remove(treasure)

    def get_potion_at(self, x, y):
        for potion in self.potions:
            if potion['x'] == x and potion['y'] == y:
                return potion
        return None

    def remove_potion(self, potion):
        if potion in self.potions:
            self.potions.remove(potion)

    def get_npc_at(self, x, y):
        for npc in self.npcs:
            if npc.x == x and npc.y == y:
                return npc
        return None

    def update_visibility(self, player_x, player_y, vision_radius=10):
        """Update which tiles are currently visible from player position"""
        # Clear current visibility
        for y in range(self.height):
            for x in range(self.width):
                self.visible[y][x] = False

        # Simple circular vision with line of sight check
        for dy in range(-vision_radius, vision_radius + 1):
            for dx in range(-vision_radius, vision_radius + 1):
                target_x = player_x + dx
                target_y = player_y + dy

                # Check if in bounds
                if 0 <= target_x < self.width and 0 <= target_y < self.height:
                    # Check distance
                    dist_sq = dx * dx + dy * dy
                    if dist_sq <= vision_radius * vision_radius:
                        # Check line of sight
                        if self.has_line_of_sight(player_x, player_y, target_x, target_y):
                            self.visible[target_y][target_x] = True
                            self.explored[target_y][target_x] = True

    def has_line_of_sight(self, x0, y0, x1, y1):
        """Bresenham's line algorithm to check if line of sight is blocked"""
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        x, y = x0, y0
        x_inc = 1 if x1 > x0 else -1
        y_inc = 1 if y1 > y0 else -1

        if dx > dy:
            error = dx / 2
            while x != x1:
                if self.map[y][x] == WALL:
                    return False
                error -= dy
                if error < 0:
                    y += y_inc
                    error += dx
                x += x_inc
        else:
            error = dy / 2
            while y != y1:
                if self.map[y][x] == WALL:
                    return False
                error -= dx
                if error < 0:
                    x += x_inc
                    error += dy
                y += y_inc

        return True

class Game:
    def __init__(self):
        # Start in fullscreen by default (toggle with F11 for development)
        self.fullscreen = True
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            display_info = pygame.display.Info()
            self.screen = pygame.display.set_mode((display_info.current_w, display_info.current_h))

        pygame.display.set_caption("The Forsaken Depths")

        # Get ACTUAL screen dimensions after creating the window
        self.screen_width = self.screen.get_width()
        self.screen_height = self.screen.get_height()

        # Calculate optimal sizes based on screen
        self.sidebar_width = max(400, int(self.screen_width * 0.25))
        game_area_width = self.screen_width - self.sidebar_width

        # Calculate cell size and room dimensions to fit screen
        self.cell_size = max(16, min(32, self.screen_height // 36))
        self.room_width = game_area_width // self.cell_size
        self.room_height = self.screen_height // self.cell_size

        self.clock = pygame.time.Clock()

        # Create fonts scaled to screen
        font_scale = self.screen_height / 1080  # Scale based on 1080p

        # Load custom fonts
        try:
            # MetalMania for titles and headers (gothic/metal style)
            self.title_font = pygame.font.Font("fonts/header_and_title/MetalMania-Regular.ttf", int(96 * font_scale))
            self.large_font = pygame.font.Font("fonts/header_and_title/MetalMania-Regular.ttf", int(56 * font_scale))

            # SpecialElite for body text (dialogue, descriptions) - using UI font instead of Bytesized
            self.font = pygame.font.Font("fonts/ui/SpecialElite-Regular.ttf", int(26 * font_scale))

            # SpecialElite for UI elements (menus, stats, controls)
            self.ui_font = pygame.font.Font("fonts/ui/SpecialElite-Regular.ttf", int(24 * font_scale))
            self.small_font = pygame.font.Font("fonts/ui/SpecialElite-Regular.ttf", int(20 * font_scale))
        except Exception as e:
            print(f"Could not load custom fonts: {e}")
            # Fallback to default fonts
            self.font = pygame.font.Font(None, int(28 * font_scale))
            self.large_font = pygame.font.Font(None, int(48 * font_scale))
            self.title_font = pygame.font.Font(None, int(72 * font_scale))
            self.ui_font = pygame.font.Font(None, int(24 * font_scale))
            self.small_font = pygame.font.Font(None, int(22 * font_scale))

        # Load screen images
        self.load_screen_images()

        # Load and play intro music
        self.load_music()

        self.player = None  # Will be created after class selection
        self.current_room = None
        self.room_number = 1
        self.running = True
        self.message = "Welcome! Find the exit to progress."
        self.combat_mode = False
        self.current_enemy = None
        self.current_enemy_data = None
        self.message_timer = 0
        self.animation_frame = 0

        # AP Combat System state
        self.combat_phase = 'allocating'  # allocating, resolving, ended
        self.combat_messages = []  # Messages to show during resolution
        self.resolution_timer = 0  # For showing resolution animations

        # Movement system
        self.move_timer = 0
        self.keys_held = set()

        # Inventory system
        self.inventory_mode = False
        self.selected_slot = 'helmet'  # Currently selected equipment slot
        self.selected_inventory_index = 0  # Currently selected inventory item
        self.viewing_equipment = True  # True = viewing equipment slots, False = viewing inventory

        # Dialogue system
        self.dialogue_mode = False
        self.current_npc = None
        self.dialogue_option_selected = 0

        # Game state system
        self.game_state = 'splash'  # splash, main_menu, class_selection, options, playing
        self.splash_timer = 180  # Show splash for 3 seconds (60 FPS * 3)
        self.main_menu_selected = 0  # 0 = Start, 1 = Options

        # Class selection system
        self.class_selection_mode = False  # Changed to False, will be True when starting game
        self.available_classes = ['warrior', 'rogue', 'tank', 'berserker']
        self.selected_class_index = 0

        # Options menu
        self.options_selected = 0
        self.walk_bobbing_enabled = True  # Walking animation toggle

        # Combat UI buttons (for mouse clicks)
        self.combat_buttons = {
            'attack_minus': None,
            'attack_plus': None,
            'defense_minus': None,
            'defense_plus': None,
            'reserve_minus': None,
            'reserve_plus': None
        }

        # Menu UI rectangles (for mouse clicks and hover)
        self.menu_items = []  # List of (rect, index) for main menu
        self.class_boxes = []  # List of (rect, index) for class selection
        self.dialogue_options = []  # List of (rect, index) for dialogue choices
        self.inventory_buttons = []  # List of (rect, action, data) for inventory
        self.options_buttons = []  # List of (rect, index) for options menu

    def load_screen_images(self):
        """Load and scale splash screen and menu background images to fill screen"""
        try:
            # Load splash screen
            splash_img = pygame.image.load("screens/snailsoupsplashscreen.png").convert_alpha()
            # Scale to fill screen while maintaining aspect ratio (crop if needed)
            img_rect = splash_img.get_rect()
            scale_x = self.screen_width / img_rect.width
            scale_y = self.screen_height / img_rect.height
            scale = max(scale_x, scale_y)  # Use max to fill screen completely
            new_width = int(img_rect.width * scale)
            new_height = int(img_rect.height * scale)
            scaled = pygame.transform.scale(splash_img, (new_width, new_height))

            # Center crop if image is larger than screen
            if new_width > self.screen_width or new_height > self.screen_height:
                x_offset = (new_width - self.screen_width) // 2
                y_offset = (new_height - self.screen_height) // 2
                self.splash_image = scaled.subsurface((x_offset, y_offset, self.screen_width, self.screen_height)).copy()
            else:
                self.splash_image = scaled
        except Exception as e:
            print(f"Could not load splash screen: {e}")
            self.splash_image = None

        try:
            # Load menu background
            menu_bg = pygame.image.load("screens/menu_background.png").convert()
            # Scale to fill screen while maintaining aspect ratio (crop if needed)
            img_rect = menu_bg.get_rect()
            scale_x = self.screen_width / img_rect.width
            scale_y = self.screen_height / img_rect.height
            scale = max(scale_x, scale_y)  # Use max to fill screen completely
            new_width = int(img_rect.width * scale)
            new_height = int(img_rect.height * scale)
            scaled = pygame.transform.scale(menu_bg, (new_width, new_height))

            # Center crop if image is larger than screen
            if new_width > self.screen_width or new_height > self.screen_height:
                x_offset = (new_width - self.screen_width) // 2
                y_offset = (new_height - self.screen_height) // 2
                self.menu_background = scaled.subsurface((x_offset, y_offset, self.screen_width, self.screen_height)).copy()
            else:
                self.menu_background = scaled
        except Exception as e:
            print(f"Could not load menu background: {e}")
            self.menu_background = None

    def save_game(self):
        """Save the current game state to a JSON file"""
        if not self.player or not self.current_room:
            return False

        try:
            save_data = {
                'player': {
                    'character_class': self.player.character_class,
                    'x': self.player.x,
                    'y': self.player.y,
                    'hp': self.player.hp,
                    'max_hp': self.player.max_hp,
                    'base_hp': self.player.base_hp,
                    'attack': self.player.attack,
                    'base_attack': self.player.base_attack,
                    'defense': self.player.defense,
                    'base_defense': self.player.base_defense,
                    'speed_multiplier': self.player.speed_multiplier,
                    'gold': self.player.gold,
                    'level': self.player.level,
                    'exp': self.player.exp,
                    'exp_to_level': self.player.exp_to_level,
                    'potions': self.player.potions,
                    'kill_count': self.player.kill_count,
                    # Save equipment
                    'equipment': {},
                    # Save inventory
                    'inventory': []
                },
                'game': {
                    'room_number': self.room_number
                }
            }

            # Save equipped items
            for slot, item in self.player.equipment.items():
                if item:
                    save_data['player']['equipment'][slot] = {
                        'name': item.name,
                        'type': item.type,
                        'attack_bonus': item.attack_bonus,
                        'defense_bonus': item.defense_bonus,
                        'hp_bonus': item.hp_bonus,
                        'sprite_path': item.sprite_path
                    }
                else:
                    save_data['player']['equipment'][slot] = None

            # Save inventory items
            for item in self.player.inventory:
                save_data['player']['inventory'].append({
                    'name': item.name,
                    'type': item.type,
                    'attack_bonus': item.attack_bonus,
                    'defense_bonus': item.defense_bonus,
                    'hp_bonus': item.hp_bonus,
                    'sprite_path': item.sprite_path
                })

            # Write to file
            with open('savegame.json', 'w') as f:
                json.dump(save_data, f, indent=2)

            self.message = "Game saved!"
            self.message_timer = 120
            return True

        except Exception as e:
            print(f"Error saving game: {e}")
            self.message = "Error saving game!"
            self.message_timer = 120
            return False

    def load_game(self):
        """Load game state from JSON file"""
        try:
            with open('savegame.json', 'r') as f:
                save_data = json.load(f)

            # Create player with saved class
            player_data = save_data['player']
            self.player = Player(player_data['character_class'])

            # Restore player stats
            self.player.x = player_data['x']
            self.player.y = player_data['y']
            self.player.display_x = float(player_data['x'])
            self.player.display_y = float(player_data['y'])
            self.player.hp = player_data['hp']
            self.player.max_hp = player_data['max_hp']
            self.player.base_hp = player_data['base_hp']
            self.player.attack = player_data['attack']
            self.player.base_attack = player_data['base_attack']
            self.player.defense = player_data['defense']
            self.player.base_defense = player_data['base_defense']
            self.player.speed_multiplier = player_data['speed_multiplier']
            self.player.gold = player_data['gold']
            self.player.level = player_data['level']
            self.player.exp = player_data['exp']
            self.player.exp_to_level = player_data['exp_to_level']
            self.player.potions = player_data['potions']
            self.player.kill_count = player_data['kill_count']

            # Clear starting equipment (we'll load saved equipment instead)
            for slot in self.player.equipment:
                self.player.equipment[slot] = None

            # Restore equipment
            for slot, item_data in player_data['equipment'].items():
                if item_data:
                    item = Item(
                        item_data['name'],
                        item_data['type'],
                        item_data['attack_bonus'],
                        item_data['defense_bonus'],
                        item_data['hp_bonus'],
                        item_data['sprite_path']
                    )
                    self.player.equipment[slot] = item

            # Restore inventory
            self.player.inventory = []
            for item_data in player_data['inventory']:
                item = Item(
                    item_data['name'],
                    item_data['type'],
                    item_data['attack_bonus'],
                    item_data['defense_bonus'],
                    item_data['hp_bonus'],
                    item_data['sprite_path']
                )
                self.player.inventory.append(item)

            # Recalculate stats based on equipment
            self.player.recalculate_stats()

            # Restore game state
            self.room_number = save_data['game']['room_number']

            # Generate the current room (this creates a new random layout)
            self.new_room()

            # Note: new_room() places the player in a safe starting position
            # We can't use the saved x,y coordinates because the room layout is randomly generated
            # The player will start in the first room of the newly generated dungeon

            self.message = "Game loaded!"
            self.message_timer = 120
            return True

        except FileNotFoundError:
            print("No save file found")
            return False
        except Exception as e:
            print(f"Error loading game: {e}")
            return False

    def save_exists(self):
        """Check if a save file exists"""
        return os.path.exists('savegame.json')

    def load_music(self):
        """Load and play the intro music"""
        try:
            # Initialize pygame mixer if not already initialized
            pygame.mixer.init()

            # Load the intro music
            pygame.mixer.music.load("music/Forsaken_Depths_intro.wav")

            # Set volume (0.0 to 1.0)
            pygame.mixer.music.set_volume(0.5)

            # Play the music on loop (-1 means loop forever)
            pygame.mixer.music.play(-1)

            print("Intro music loaded and playing")
        except Exception as e:
            print(f"Could not load intro music: {e}")

    def new_room(self):
        self.current_room = Room(self.room_width, self.room_height, self.room_number)
        # Place player in first room
        if self.current_room.rooms:
            first_room = self.current_room.rooms[0]
            self.player.x = first_room['x'] + first_room['width'] // 2
            self.player.y = first_room['y'] + first_room['height'] // 2
        else:
            # Fallback if no rooms generated
            self.player.x = 2
            self.player.y = self.current_room.height // 2
        # Initialize display position
        self.player.display_x = float(self.player.x)
        self.player.display_y = float(self.player.y)

        # Clear enemies near player start position (safe zone)
        safe_radius = 10  # Manhattan distance
        monsters_to_remove = []
        for monster_data in self.current_room.monsters:
            distance = abs(monster_data['x'] - self.player.x) + abs(monster_data['y'] - self.player.y)
            if distance <= safe_radius:
                monsters_to_remove.append(monster_data)

        for monster in monsters_to_remove:
            self.current_room.monsters.remove(monster)

        # Initialize monster instances with home positions
        for monster_data in self.current_room.monsters:
            monster_data['instance'] = Monster(monster_data['type'], self.room_number)
            monster_data['instance'].home_x = monster_data['x']
            monster_data['instance'].home_y = monster_data['y']
            # Initialize interpolated position to current position
            monster_data['instance'].display_x = float(monster_data['x'])
            monster_data['instance'].display_y = float(monster_data['y'])

        self.message = f"Entered room {self.room_number}"
        self.message_timer = 180

    def draw_text(self, text, x, y, color=WHITE, font=None):
        if font is None:
            font = self.font
        surface = font.render(text, True, color)
        self.screen.blit(surface, (x, y))

    def draw_hp_bar(self, x, y, width, height, current, maximum, color=GREEN):
        pygame.draw.rect(self.screen, DARK_GRAY, (x, y, width, height))
        pygame.draw.rect(self.screen, WHITE, (x, y, width, height), 2)
        fill_width = int((current / maximum) * width)
        if fill_width > 0:
            pygame.draw.rect(self.screen, color, (x, y, fill_width, height))

    def draw_exp_bar(self, x, y, width, height):
        pygame.draw.rect(self.screen, DARK_GRAY, (x, y, width, height))
        pygame.draw.rect(self.screen, WHITE, (x, y, width, height), 2)
        fill_width = int((self.player.exp / self.player.exp_to_level) * width)
        if fill_width > 0:
            pygame.draw.rect(self.screen, CYAN, (x, y, fill_width, height))

    def draw_ap_bar(self, x, y, width, height, allocated, maximum, color):
        """Draw an AP allocation bar"""
        pygame.draw.rect(self.screen, DARK_GRAY, (x, y, width, height))
        pygame.draw.rect(self.screen, WHITE, (x, y, width, height), 2)
        if allocated > 0 and maximum > 0:
            fill_width = int((allocated / maximum) * width)
            pygame.draw.rect(self.screen, color, (x, y, fill_width, height))

    def draw_sprite_3x3(self, sprite_name, base_x, base_y, is_visible=True):
        """Draw a 3x3 character sprite at the given position"""
        if sprite_name not in SPRITES:
            return

        sprite = SPRITES[sprite_name]
        colors = SPRITE_COLORS[sprite_name]

        # Each sprite occupies 3x3 cells
        cell_third = self.cell_size // 3

        for sy in range(3):
            for sx in range(3):
                char = sprite[sy][sx]
                if char == ' ':  # Skip empty cells
                    continue

                color = colors[sy][sx]

                # Apply fog of war dimming if not visible
                if not is_visible:
                    color = (color[0] // 3, color[1] // 3, color[2] // 3)

                # Calculate position for this character in the 3x3 grid
                px = base_x + sx * cell_third
                py = base_y + sy * cell_third

                # Draw the character
                text_surface = self.small_font.render(char, True, color)
                text_rect = text_surface.get_rect(center=(px + cell_third//2, py + cell_third//2))
                self.screen.blit(text_surface, text_rect)

    def draw_tile(self, tile_name, x, y, is_visible=True):
        """Draw a tile at the specified grid position with fog of war"""
        tile = tile_loader.get_scaled_tile(TILE_PATHS[tile_name], self.cell_size)
        if tile:
            px = x * self.cell_size
            py = y * self.cell_size

            # Apply fog of war dimming
            if not is_visible:
                # Create a dimmed version
                dimmed = tile.copy()
                dimmed.fill((85, 85, 85, 255), special_flags=pygame.BLEND_RGBA_MULT)
                self.screen.blit(dimmed, (px, py))
            else:
                self.screen.blit(tile, (px, py))

    def draw_player_with_equipment(self, x, y):
        """Draw the player with layered equipment sprites"""
        import math

        # Use float coordinates for smooth movement
        px = x * self.cell_size
        py = y * self.cell_size

        # Add walking bob animation (vertical bounce) if enabled
        if self.walk_bobbing_enabled:
            bob_offset = math.sin(self.player.walk_cycle) * self.player.walk_bob_amount
            py += bob_offset

        # Layer order (back to front):
        # 1. Base player sprite
        # 2. Legs
        # 3. Boots
        # 4. Chest armor
        # 5. Shoulders/Cloak
        # 6. Gloves
        # 7. Helmet
        # 8. Shield (left hand)
        # 9. Weapon (right hand)

        # Draw base player
        base_tile = tile_loader.get_scaled_tile(TILE_PATHS['player'], self.cell_size)
        if base_tile:
            self.screen.blit(base_tile, (px, py))

        # Draw equipment layers
        layer_order = ['legs', 'boots', 'chest', 'shoulders', 'gloves', 'helmet', 'shield', 'weapon']

        for slot in layer_order:
            equipped_item = self.player.equipment.get(slot)
            if equipped_item and equipped_item.sprite_path:
                equipment_tile = tile_loader.get_scaled_tile(equipped_item.sprite_path, self.cell_size)
                if equipment_tile:
                    self.screen.blit(equipment_tile, (px, py))

    def draw_room(self):
        # Update visibility before drawing
        self.current_room.update_visibility(self.player.x, self.player.y)

        game_area_width = self.room_width * self.cell_size
        pygame.draw.rect(self.screen, BLACK, (0, 0, game_area_width, self.screen_height))

        # Draw floor and walls
        for y in range(self.current_room.height):
            for x in range(self.current_room.width):
                px = x * self.cell_size
                py = y * self.cell_size

                # Check fog of war state
                is_visible = self.current_room.visible[y][x]
                is_explored = self.current_room.explored[y][x]

                # Skip completely unexplored tiles
                if not is_explored:
                    pygame.draw.rect(self.screen, BLACK, (px, py, self.cell_size, self.cell_size))
                    continue

                char = self.current_room.map[y][x]

                # Draw floor/background using tiles
                if char == FLOOR:
                    self.draw_tile('floor', x, y, is_visible)
                elif char == WALL:
                    self.draw_tile('wall', x, y, is_visible)

        # Draw entities using tiles
        # Draw exit
        if self.current_room.exit_pos:
            ex, ey = self.current_room.exit_pos
            if self.current_room.explored[ey][ex]:
                is_visible = self.current_room.visible[ey][ex]
                if is_visible:  # Only show exit if visible
                    self.draw_tile('exit', ex, ey, is_visible)

        # Draw treasures
        for treasure in self.current_room.treasures:
            tx, ty = treasure['x'], treasure['y']
            if self.current_room.explored[ty][tx]:
                is_visible = self.current_room.visible[ty][tx]
                if is_visible:  # Only show if visible
                    self.draw_tile('treasure', tx, ty, is_visible)

        # Draw potions
        for potion in self.current_room.potions:
            px_coord, py_coord = potion['x'], potion['y']
            if self.current_room.explored[py_coord][px_coord]:
                is_visible = self.current_room.visible[py_coord][px_coord]
                if is_visible:  # Only show if visible
                    self.draw_tile('potion', px_coord, py_coord, is_visible)

        # Draw NPCs
        for npc in self.current_room.npcs:
            if self.current_room.explored[npc.y][npc.x]:
                is_visible = self.current_room.visible[npc.y][npc.x]
                if is_visible:  # Only show if visible
                    self.draw_tile(npc.type, npc.x, npc.y, is_visible)

        # Draw monsters
        for monster in self.current_room.monsters:
            mx, my = monster['x'], monster['y']
            if self.current_room.explored[my][mx]:
                is_visible = self.current_room.visible[my][mx]
                if is_visible:  # Only show if visible
                    # Use interpolated position for smooth movement
                    monster_instance = monster['instance']
                    display_mx = monster_instance.display_x
                    display_my = monster_instance.display_y

                    if monster_instance.state == 'sleeping':
                        # Draw dimmed (sleeping state) with interpolation
                        tile = tile_loader.get_scaled_tile(TILE_PATHS[monster['type']], self.cell_size)
                        if tile:
                            px = display_mx * self.cell_size
                            py = display_my * self.cell_size
                            dimmed = tile.copy()
                            dimmed.fill((120, 120, 120, 255), special_flags=pygame.BLEND_RGBA_MULT)
                            self.screen.blit(dimmed, (px, py))
                    else:
                        # Draw normal (active/pursuing) with interpolation
                        tile = tile_loader.get_scaled_tile(TILE_PATHS[monster['type']], self.cell_size)
                        if tile:
                            px = display_mx * self.cell_size
                            py = display_my * self.cell_size
                            self.screen.blit(tile, (px, py))

        # Draw player with equipment (always visible) using interpolated position
        self.draw_player_with_equipment(self.player.display_x, self.player.display_y)

    def draw_sidebar(self):
        sidebar_x = self.room_width * self.cell_size
        pygame.draw.rect(self.screen, (20, 20, 30), (sidebar_x, 0, self.sidebar_width, self.screen_height))
        pygame.draw.line(self.screen, WHITE, (sidebar_x, 0), (sidebar_x, self.screen_height), 2)

        y_offset = 20
        # Center the title text in the sidebar
        title_text = "HERO STATUS"
        title_surface = self.large_font.render(title_text, True, GOLD)
        title_width = title_surface.get_width()
        title_x = sidebar_x + (self.sidebar_width - title_width) // 2
        self.screen.blit(title_surface, (title_x, y_offset))
        y_offset += 60

        # Player Stats Section
        pygame.draw.rect(self.screen, (30, 30, 40), (sidebar_x + 10, y_offset, self.sidebar_width - 20, 180), border_radius=5)
        pygame.draw.rect(self.screen, GOLD, (sidebar_x + 10, y_offset, self.sidebar_width - 20, 180), 2, border_radius=5)
        y_offset += 15

        self.draw_text("HEALTH", sidebar_x + 20, y_offset, RED)
        y_offset += 25
        self.draw_hp_bar(sidebar_x + 20, y_offset, self.sidebar_width - 60, 25, self.player.hp, self.player.max_hp, GREEN)
        self.draw_text(f"{self.player.hp}/{self.player.max_hp}", sidebar_x + 30, y_offset + 3, WHITE, self.small_font)
        y_offset += 40

        self.draw_text(f"LEVEL {self.player.level}", sidebar_x + 20, y_offset, YELLOW)
        y_offset += 25
        self.draw_exp_bar(sidebar_x + 20, y_offset, self.sidebar_width - 60, 20)
        self.draw_text(f"{self.player.exp}/{self.player.exp_to_level} EXP", sidebar_x + 30, y_offset + 2, WHITE, self.small_font)
        y_offset += 35

        self.draw_text(f"Gold: {self.player.gold}", sidebar_x + 20, y_offset, GOLD)
        y_offset += 30

        # Combat Stats Section
        y_offset += 20
        pygame.draw.rect(self.screen, (30, 30, 40), (sidebar_x + 10, y_offset, self.sidebar_width - 20, 120), border_radius=5)
        pygame.draw.rect(self.screen, CYAN, (sidebar_x + 10, y_offset, self.sidebar_width - 20, 120), 2, border_radius=5)
        y_offset += 15

        self.draw_text("COMBAT STATS", sidebar_x + 20, y_offset, CYAN)
        y_offset += 30
        self.draw_text(f"Attack:  {self.player.attack}", sidebar_x + 20, y_offset, ORANGE)
        y_offset += 25
        self.draw_text(f"Defense: {self.player.defense}", sidebar_x + 20, y_offset, BLUE)
        y_offset += 25
        self.draw_text(f"Potions: {self.player.potions}", sidebar_x + 20, y_offset, GREEN)

        # Room Info Section
        y_offset += 50
        pygame.draw.rect(self.screen, (30, 30, 40), (sidebar_x + 10, y_offset, self.sidebar_width - 20, 80), border_radius=5)
        pygame.draw.rect(self.screen, MAGENTA, (sidebar_x + 10, y_offset, self.sidebar_width - 20, 80), 2, border_radius=5)
        y_offset += 15

        self.draw_text("LOCATION", sidebar_x + 20, y_offset, MAGENTA)
        y_offset += 30
        self.draw_text(f"Room: {self.room_number}", sidebar_x + 20, y_offset, WHITE)

        # Inventory Button
        y_offset += 50
        button_width = self.sidebar_width - 40
        button_height = 45
        button_x = sidebar_x + 20
        button_y = y_offset
        inv_button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        mouse_pos = pygame.mouse.get_pos()
        inv_hover = inv_button_rect.collidepoint(mouse_pos) and not self.combat_mode
        self.sidebar_buttons = {'inventory': self.draw_button(button_x, button_y, button_width, button_height, "INVENTORY (I)", CYAN, inv_hover, text_color=BLACK)}

        # Controls Section
        y_offset = self.screen_height - 240
        self.draw_text("CONTROLS", sidebar_x + 20, y_offset, GRAY)
        y_offset += 25
        self.draw_text("WASD / Arrows - Move", sidebar_x + 20, y_offset, GRAY, self.small_font)
        y_offset += 20
        self.draw_text("I - Inventory", sidebar_x + 20, y_offset, GRAY, self.small_font)
        y_offset += 20
        self.draw_text("P - Use Potion", sidebar_x + 20, y_offset, GRAY, self.small_font)
        y_offset += 20
        self.draw_text("S - Save Game", sidebar_x + 20, y_offset, GRAY, self.small_font)
        y_offset += 20
        self.draw_text("F11 - Fullscreen", sidebar_x + 20, y_offset, GRAY, self.small_font)
        y_offset += 20
        self.draw_text("ESC - Quit", sidebar_x + 20, y_offset, GRAY, self.small_font)

        # Message at bottom
        if self.message_timer > 0:
            y_offset = self.screen_height - 60
            pygame.draw.rect(self.screen, (40, 40, 50), (sidebar_x + 10, y_offset, self.sidebar_width - 20, 50), border_radius=5)
            words = self.message.split()
            lines = []
            current_line = []
            for word in words:
                test_line = ' '.join(current_line + [word])
                if len(test_line) > 35:
                    if current_line:
                        lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    current_line.append(word)
            if current_line:
                lines.append(' '.join(current_line))

            for i, line in enumerate(lines[:2]):
                self.draw_text(line, sidebar_x + 20, y_offset + 10 + (i * 20), YELLOW, self.small_font)

    def draw_combat_overlay(self):
        """Draw redesigned combat UI with side-by-side layout"""
        # Dark overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        # Main combat box - wider for side-by-side layout
        box_width = min(1000, int(self.screen_width * 0.75))
        box_height = min(650, int(self.screen_height * 0.75))
        box_x = (self.screen_width - box_width) // 2
        box_y = (self.screen_height - box_height) // 2

        pygame.draw.rect(self.screen, (20, 20, 30), (box_x, box_y, box_width, box_height), border_radius=10)
        pygame.draw.rect(self.screen, RED, (box_x, box_y, box_width, box_height), 3, border_radius=10)

        # Title at top
        title = f"COMBAT"
        title_surface = self.large_font.render(title, True, RED)
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, box_y + 30))
        self.screen.blit(title_surface, title_rect)

        # --- SIDE-BY-SIDE CHARACTER PANELS ---
        panel_top = box_y + 80
        panel_width = (box_width - 100) // 2
        panel_height = 180
        panel_gap = 60

        # Player panel (left)
        player_x = box_x + 30
        pygame.draw.rect(self.screen, (30, 40, 50), (player_x, panel_top, panel_width, panel_height), border_radius=8)
        pygame.draw.rect(self.screen, GREEN, (player_x, panel_top, panel_width, panel_height), 2, border_radius=8)

        py = panel_top + 15
        self.draw_text("YOUR HERO", player_x + 15, py, YELLOW, self.font)
        py += 35
        self.draw_text(f"{self.player.character_class.upper()} - Level {self.player.level}", player_x + 15, py, WHITE, self.small_font)
        py += 30

        # Player HP bar
        self.draw_text("HP:", player_x + 15, py, GREEN, self.small_font)
        py += 20
        self.draw_hp_bar(player_x + 15, py, panel_width - 30, 28, self.player.hp, self.player.max_hp, GREEN)
        self.draw_text(f"{self.player.hp}/{self.player.max_hp}", player_x + 25, py + 5, WHITE, self.small_font)
        py += 40

        # Player stats
        self.draw_text(f"ATK: {self.player.attack}  DEF: {self.player.defense}", player_x + 15, py, GRAY, self.small_font)

        # Enemy panel (right)
        enemy_x = box_x + box_width - panel_width - 30
        pygame.draw.rect(self.screen, (50, 30, 30), (enemy_x, panel_top, panel_width, panel_height), border_radius=8)
        pygame.draw.rect(self.screen, RED, (enemy_x, panel_top, panel_width, panel_height), 2, border_radius=8)

        ey = panel_top + 15
        self.draw_text(f"{self.current_enemy.name.upper()}", enemy_x + 15, ey, RED, self.font)
        ey += 35
        self.draw_text(f"Level {self.current_enemy.level}", enemy_x + 15, ey, WHITE, self.small_font)
        ey += 30

        # Enemy HP bar
        self.draw_text("HP:", enemy_x + 15, ey, BRIGHT_RED, self.small_font)
        ey += 20
        self.draw_hp_bar(enemy_x + 15, ey, panel_width - 30, 28, self.current_enemy.hp, self.current_enemy.max_hp, BRIGHT_RED)
        self.draw_text(f"{self.current_enemy.hp}/{self.current_enemy.max_hp}", enemy_x + 25, ey + 5, WHITE, self.small_font)
        ey += 40

        # Enemy stats
        self.draw_text(f"ATK: {self.current_enemy.attack}", enemy_x + 15, ey, GRAY, self.small_font)

        # --- AP ALLOCATION SECTION ---
        ap_section_y = panel_top + panel_height + 40

        # Get mouse position (needed for both phases)
        mouse_pos = pygame.mouse.get_pos()

        if self.combat_phase == 'allocating':
            # AP header with available points
            ap_header = f"ALLOCATE ACTION POINTS"
            header_surface = self.font.render(ap_header, True, CYAN)
            header_rect = header_surface.get_rect(center=(self.screen_width // 2, ap_section_y))
            self.screen.blit(header_surface, header_rect)

            # Available AP display
            ap_available_y = ap_section_y + 30
            ap_text = f"Available: {self.player.current_ap - self.player.ap_attack - self.player.ap_defense - self.player.ap_reserve} AP"
            if self.player.reserved_ap > 0:
                ap_text += f"  (Banked: +{self.player.reserved_ap})"
            ap_surface = self.small_font.render(ap_text, True, WHITE)
            ap_rect = ap_surface.get_rect(center=(self.screen_width // 2, ap_available_y))
            self.screen.blit(ap_surface, ap_rect)

            # AP allocation bars - with clickable buttons
            bar_y = ap_available_y + 40
            button_size = 28
            button_gap = 4
            buttons_width = button_size * 2 + button_gap
            bar_start_x = box_x + 50 + buttons_width + 10
            bar_width = box_width - 100 - buttons_width - 10
            bar_height = 32
            bar_spacing = 70

            # Attack bar
            self.draw_text("ATTACK", bar_start_x, bar_y, ORANGE, self.font)

            # Draw [−][+] buttons
            btn_y = bar_y + 23
            btn_x = box_x + 50
            # Check hover for minus button
            minus_rect_temp = pygame.Rect(btn_x, btn_y, button_size, button_size)
            minus_hover = minus_rect_temp.collidepoint(mouse_pos)
            self.combat_buttons['attack_minus'] = self.draw_button(btn_x, btn_y, button_size, button_size, "−", ORANGE, minus_hover)

            # Check hover for plus button
            plus_rect_temp = pygame.Rect(btn_x + button_size + button_gap, btn_y, button_size, button_size)
            plus_hover = plus_rect_temp.collidepoint(mouse_pos)
            self.combat_buttons['attack_plus'] = self.draw_button(btn_x + button_size + button_gap, btn_y, button_size, button_size, "+", ORANGE, plus_hover)

            self.draw_ap_bar(bar_start_x, bar_y + 25, bar_width, bar_height, self.player.ap_attack, self.player.current_ap, ORANGE)
            damage_preview = int(self.player.ap_attack * self.player.attack * self.player.attack_multiplier)
            self.draw_text(f"{self.player.ap_attack} AP ({damage_preview} DMG)", bar_start_x + 10, bar_y + 30, WHITE, self.small_font)
            bar_y += bar_spacing

            # Defense bar
            self.draw_text("DEFENSE", bar_start_x, bar_y, BLUE, self.font)

            # Draw [−][+] buttons
            btn_y = bar_y + 23
            minus_rect_temp = pygame.Rect(btn_x, btn_y, button_size, button_size)
            minus_hover = minus_rect_temp.collidepoint(mouse_pos)
            self.combat_buttons['defense_minus'] = self.draw_button(btn_x, btn_y, button_size, button_size, "−", BLUE, minus_hover)

            plus_rect_temp = pygame.Rect(btn_x + button_size + button_gap, btn_y, button_size, button_size)
            plus_hover = plus_rect_temp.collidepoint(mouse_pos)
            self.combat_buttons['defense_plus'] = self.draw_button(btn_x + button_size + button_gap, btn_y, button_size, button_size, "+", BLUE, plus_hover)

            self.draw_ap_bar(bar_start_x, bar_y + 25, bar_width, bar_height, self.player.ap_defense, self.player.current_ap, BLUE)
            defense_preview = int(self.player.ap_defense * self.player.defense * self.player.defense_multiplier)
            self.draw_text(f"{self.player.ap_defense} AP ({defense_preview} DEF)", bar_start_x + 10, bar_y + 30, WHITE, self.small_font)
            bar_y += bar_spacing

            # Reserve bar
            self.draw_text("RESERVE", bar_start_x, bar_y, PURPLE, self.font)

            # Draw [−][+] buttons
            btn_y = bar_y + 23
            minus_rect_temp = pygame.Rect(btn_x, btn_y, button_size, button_size)
            minus_hover = minus_rect_temp.collidepoint(mouse_pos)
            self.combat_buttons['reserve_minus'] = self.draw_button(btn_x, btn_y, button_size, button_size, "−", PURPLE, minus_hover)

            plus_rect_temp = pygame.Rect(btn_x + button_size + button_gap, btn_y, button_size, button_size)
            plus_hover = plus_rect_temp.collidepoint(mouse_pos)
            self.combat_buttons['reserve_plus'] = self.draw_button(btn_x + button_size + button_gap, btn_y, button_size, button_size, "+", PURPLE, plus_hover)

            self.draw_ap_bar(bar_start_x, bar_y + 25, bar_width, bar_height, self.player.ap_reserve, self.player.current_ap, PURPLE)
            self.draw_text(f"{self.player.ap_reserve} AP (saved for next turn)", bar_start_x + 10, bar_y + 30, WHITE, self.small_font)
            bar_y += bar_spacing + 10

            # Fight button
            button_width = 280
            button_height = 50
            button_x = (self.screen_width - button_width) // 2
            button_y = bar_y + 10
            execute_rect = pygame.Rect(button_x, button_y, button_width, button_height)
            execute_hover = execute_rect.collidepoint(mouse_pos)
            self.combat_buttons['execute'] = self.draw_button(button_x, button_y, button_width, button_height, "Fight!", GOLD, execute_hover, text_color=BLACK)

        # Show combat messages (resolution phase) - in dedicated area
        if self.combat_messages and self.combat_phase == 'resolving':
            # Draw a dedicated results box
            result_box_y = panel_top + panel_height + 50
            result_box_height = 280
            result_box_x = box_x + 40
            result_box_width = box_width - 80

            pygame.draw.rect(self.screen, (40, 40, 60), (result_box_x, result_box_y, result_box_width, result_box_height), border_radius=8)
            pygame.draw.rect(self.screen, CYAN, (result_box_x, result_box_y, result_box_width, result_box_height), 2, border_radius=8)

            # Title
            title_y = result_box_y + 20
            title = "TURN RESULTS"
            title_surface = self.font.render(title, True, CYAN)
            title_rect = title_surface.get_rect(center=(self.screen_width // 2, title_y))
            self.screen.blit(title_surface, title_rect)

            # Messages
            msg_y = title_y + 40
            for msg in self.combat_messages:
                if "---" in msg:
                    msg_y += 10  # Add spacing for separators
                    continue

                # Color coding
                if "VICTORY" in msg or "LEVEL UP" in msg:
                    color = GOLD
                elif "You deal" in msg or "You blocked" in msg:
                    color = GREEN
                elif "deals" in msg and "damage" in msg:
                    color = RED
                elif "Found" in msg:
                    color = CYAN
                else:
                    color = WHITE

                msg_surface = self.small_font.render(msg, True, color)
                msg_rect = msg_surface.get_rect(center=(self.screen_width // 2, msg_y))
                self.screen.blit(msg_surface, msg_rect)
                msg_y += 28

            # Continue/Next Turn button
            button_width = 240
            button_height = 45
            button_x = (self.screen_width - button_width) // 2
            button_y = result_box_y + result_box_height - 60
            continue_rect = pygame.Rect(button_x, button_y, button_width, button_height)
            continue_hover = continue_rect.collidepoint(mouse_pos)

            if not self.current_enemy or not self.current_enemy.is_alive() or self.player.hp <= 0:
                self.combat_buttons['continue'] = self.draw_button(button_x, button_y, button_width, button_height, "CONTINUE", GRAY, continue_hover)
            else:
                self.combat_buttons['next_turn'] = self.draw_button(button_x, button_y, button_width, button_height, "NEXT TURN", GOLD, continue_hover)

    def draw_class_selection_screen(self):
        """Draw the character class selection screen"""
        self.screen.fill(BLACK)

        # Title
        title_text = "SELECT YOUR CLASS"
        title_surface = self.large_font.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, 80))
        self.screen.blit(title_surface, title_rect)

        # Class stats data
        class_info = {
            'warrior': {
                'name': 'Warrior',
                'hp': 120,
                'attack': 12,
                'defense': 8,
                'speed': 'Normal',
                'description': 'Balanced fighter with high HP and defense',
                'color': ORANGE
            },
            'rogue': {
                'name': 'Rogue',
                'hp': 80,
                'attack': 15,
                'defense': 3,
                'speed': 'Fast',
                'description': 'Fast and deadly, low defense but high damage',
                'color': GREEN
            },
            'tank': {
                'name': 'Tank',
                'hp': 150,
                'attack': 8,
                'defense': 12,
                'speed': 'Slow',
                'description': 'Maximum HP and defense, slower movement',
                'color': BLUE
            },
            'berserker': {
                'name': 'Berserker',
                'hp': 100,
                'attack': 18,
                'defense': 2,
                'speed': 'Fast',
                'description': 'Glass cannon - devastating attacks but fragile',
                'color': RED
            }
        }

        # Calculate layout for 2x2 grid
        box_width = 550
        box_height = 220
        horizontal_spacing = 40
        vertical_spacing = 40

        # Calculate starting position to center the 2x2 grid
        total_width = (box_width * 2) + horizontal_spacing
        total_height = (box_height * 2) + vertical_spacing
        start_x = (self.screen_width - total_width) // 2
        start_y = (self.screen_height - total_height) // 2 - 50

        # Clear and rebuild class boxes list for mouse detection
        self.class_boxes = []
        mouse_pos = pygame.mouse.get_pos()

        # Draw each class option in 2x2 grid
        for i, class_key in enumerate(self.available_classes):
            info = class_info[class_key]
            is_selected = i == self.selected_class_index

            # Calculate position in 2x2 grid (row, col)
            row = i // 2  # 0 or 1
            col = i % 2   # 0 or 1

            box_x = start_x + (col * (box_width + horizontal_spacing))
            box_y = start_y + (row * (box_height + vertical_spacing))

            # Create clickable rectangle
            box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
            self.class_boxes.append((box_rect, i))

            # Check if mouse is hovering
            is_hovering = box_rect.collidepoint(mouse_pos)

            # Draw selection box with hover effect
            if is_selected:
                pygame.draw.rect(self.screen, info['color'], box_rect, border_radius=10)
                pygame.draw.rect(self.screen, GOLD, box_rect, 5, border_radius=10)
            elif is_hovering:
                # Lighter background on hover
                hover_color = tuple(min(c + 20, 255) for c in (30, 30, 40))
                pygame.draw.rect(self.screen, hover_color, box_rect, border_radius=10)
                pygame.draw.rect(self.screen, info['color'], box_rect, 4, border_radius=10)
            else:
                pygame.draw.rect(self.screen, (30, 30, 40), box_rect, border_radius=10)
                pygame.draw.rect(self.screen, info['color'], box_rect, 3, border_radius=10)

            # Class name
            name_color = BLACK if is_selected else info['color']
            name_surface = self.large_font.render(info['name'], True, name_color if is_selected else info['color'])
            self.screen.blit(name_surface, (box_x + 20, box_y + 15))

            # Stats (increased spacing from class name)
            stat_y = box_y + 75
            stat_color = BLACK if is_selected else WHITE
            self.draw_text(f"HP: {info['hp']}  |  ATK: {info['attack']}  |  DEF: {info['defense']}  |  Speed: {info['speed']}",
                          box_x + 20, stat_y, stat_color, self.font)

            # Description
            desc_y = box_y + 110
            desc_color = (20, 20, 20) if is_selected else GRAY
            self.draw_text(info['description'], box_x + 20, desc_y, desc_color, self.small_font)

        # Controls
        controls_y = self.screen_height - 100
        self.draw_text("Click or Arrow Keys: Navigate  |  ENTER: Confirm  |  ESC: Quit",
                      self.screen_width // 2 - 300, controls_y, GRAY, self.font)

    def draw_inventory_screen(self):
        """Draw the inventory/equipment screen with clickable areas"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(220)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        box_width = min(1200, int(self.screen_width * 0.8))
        box_height = min(800, int(self.screen_height * 0.85))
        box_x = (self.screen_width - box_width) // 2
        box_y = (self.screen_height - box_height) // 2

        pygame.draw.rect(self.screen, (20, 20, 30), (box_x, box_y, box_width, box_height), border_radius=10)
        pygame.draw.rect(self.screen, GOLD, (box_x, box_y, box_width, box_height), 3, border_radius=10)

        # Title
        title_surface = self.large_font.render("INVENTORY & EQUIPMENT", True, GOLD)
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, box_y + 30))
        self.screen.blit(title_surface, title_rect)

        # Close button (X) in top right corner
        close_button_size = 40
        close_button_x = box_x + box_width - close_button_size - 15
        close_button_y = box_y + 15
        close_rect = pygame.Rect(close_button_x, close_button_y, close_button_size, close_button_size)
        mouse_pos_temp = pygame.mouse.get_pos()
        close_hover = close_rect.collidepoint(mouse_pos_temp)
        self.inventory_buttons = {'close': self.draw_button(close_button_x, close_button_y, close_button_size, close_button_size, "X", RED, close_hover)}

        # Split into two columns
        left_column_x = box_x + 40
        right_column_x = box_x + box_width // 2 + 20
        content_y = box_y + 80

        # Clear clickable areas
        self.equipment_rects = {}
        self.inventory_rects = []
        mouse_pos = pygame.mouse.get_pos()

        # LEFT COLUMN: Equipment Slots
        self.draw_text("EQUIPMENT", left_column_x, content_y, CYAN, self.font)
        content_y += 35

        equipment_slots = ['helmet', 'shoulders', 'chest', 'gloves', 'legs', 'boots', 'weapon', 'shield']
        slot_y = content_y
        for slot in equipment_slots:
            item = self.player.equipment[slot]
            is_selected = self.viewing_equipment and self.selected_slot == slot

            # Create clickable area for slot
            slot_rect = pygame.Rect(left_column_x - 10, slot_y - 5, box_width // 2 - 60, 60)
            self.equipment_rects[slot] = slot_rect

            # Check if mouse is hovering
            is_hovering = slot_rect.collidepoint(mouse_pos)

            # Draw selection/hover highlight
            if is_selected or is_hovering:
                bg_color = (70, 60, 30) if is_hovering else (50, 50, 80)
                pygame.draw.rect(self.screen, bg_color, slot_rect, border_radius=5)

            # Slot name
            slot_name = slot.capitalize()
            color = YELLOW if is_selected or is_hovering else WHITE
            self.draw_text(f"{slot_name}:", left_column_x, slot_y, color, self.font)

            # Item info
            if item:
                self.draw_text(item.name, left_column_x + 20, slot_y + 22, GREEN, self.small_font)
                self.draw_text(item.get_description(), left_column_x + 20, slot_y + 40, GRAY, self.small_font)
            else:
                self.draw_text("[Empty]", left_column_x + 20, slot_y + 22, DARK_GRAY, self.small_font)

            slot_y += 70

        # RIGHT COLUMN: Inventory/Backpack
        inv_y = content_y
        self.draw_text("BACKPACK", right_column_x, inv_y, CYAN, self.font)
        self.draw_text(f"({len(self.player.inventory)}/{self.player.max_inventory_size})",
                      right_column_x + 180, inv_y, GRAY, self.font)
        inv_y += 35

        if not self.player.inventory:
            self.draw_text("Empty", right_column_x, inv_y, DARK_GRAY, self.small_font)
        else:
            for i, item in enumerate(self.player.inventory):
                is_selected = not self.viewing_equipment and self.selected_inventory_index == i

                # Create clickable area for inventory item
                item_rect = pygame.Rect(right_column_x - 10, inv_y - 5, box_width // 2 - 60, 60)
                self.inventory_rects.append((item_rect, i))

                # Check if mouse is hovering
                is_hovering = item_rect.collidepoint(mouse_pos)

                # Draw selection/hover highlight
                if is_selected or is_hovering:
                    bg_color = (70, 60, 30) if is_hovering else (50, 50, 80)
                    pygame.draw.rect(self.screen, bg_color, item_rect, border_radius=5)

                color = YELLOW if is_selected or is_hovering else WHITE
                self.draw_text(f"{i + 1}. {item.name}", right_column_x, inv_y, color, self.font)
                self.draw_text(f"   {item.type.capitalize()} - {item.get_description()}",
                             right_column_x, inv_y + 22, GRAY if not (is_selected or is_hovering) else WHITE, self.small_font)

                inv_y += 60

                # Stop if we run out of space
                if inv_y > box_y + box_height - 150:
                    remaining = len(self.player.inventory) - i - 1
                    if remaining > 0:
                        self.draw_text(f"... and {remaining} more items", right_column_x, inv_y, GRAY, self.small_font)
                    break

        # Stats summary at bottom
        stats_y = box_y + box_height - 100
        pygame.draw.line(self.screen, GRAY, (box_x + 20, stats_y - 10), (box_x + box_width - 20, stats_y - 10), 2)

        self.draw_text(f"ATK: {self.player.attack} ({self.player.base_attack} base)", box_x + 50, stats_y, ORANGE)
        self.draw_text(f"DEF: {self.player.defense} ({self.player.base_defense} base)", box_x + 300, stats_y, BLUE)
        self.draw_text(f"HP: {self.player.max_hp} ({self.player.base_hp} base)", box_x + 550, stats_y, GREEN)

        # Controls at bottom
        controls_y = box_y + box_height - 55
        if self.viewing_equipment:
            self.draw_text("Click to select/unequip  |  TAB: Switch to Backpack  |  I/ESC: Close",
                          box_x + 50, controls_y, GRAY, self.small_font)
        else:
            self.draw_text("Click to select/equip  |  TAB: Switch to Equipment  |  I/ESC: Close",
                          box_x + 50, controls_y, GRAY, self.small_font)

    def draw_splash_screen(self):
        """Draw the Snail Soup Games splash screen"""
        self.screen.fill(BLACK)

        # Draw splash image if loaded
        if self.splash_image:
            self.screen.blit(self.splash_image, (0, 0))
        else:
            # Fallback to text if image not loaded
            company_text = self.title_font.render("Snail Soup Games", True, CYAN)
            company_rect = company_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            self.screen.blit(company_text, company_rect)

        # Fade effect based on timer
        if self.splash_timer < 30:  # Fade out in last 0.5 seconds
            alpha = int((self.splash_timer / 30) * 255)
            fade_surface = pygame.Surface((self.screen_width, self.screen_height))
            fade_surface.set_alpha(255 - alpha)
            fade_surface.fill(BLACK)
            self.screen.blit(fade_surface, (0, 0))

    def draw_main_menu(self):
        """Draw the main menu screen with background"""
        self.screen.fill(BLACK)

        # Draw background image if loaded
        if self.menu_background:
            self.screen.blit(self.menu_background, (0, 0))
            # Add a semi-transparent dark overlay for better text visibility
            overlay = pygame.Surface((self.screen_width, self.screen_height))
            overlay.set_alpha(100)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
        else:
            # Fallback gradient background if image not loaded
            for i in range(0, self.screen_height, 4):
                darkness = int(20 + (i / self.screen_height) * 40)
                pygame.draw.line(self.screen, (darkness, darkness, darkness * 0.6),
                               (0, i), (self.screen_width, i), 4)

        # Game title
        title_y = self.screen_height // 4
        title_text = self.title_font.render("THE FORSAKEN DEPTHS", True, GOLD)
        title_rect = title_text.get_rect(center=(self.screen_width // 2, title_y))

        # Title shadow
        shadow_text = self.title_font.render("THE FORSAKEN DEPTHS", True, (40, 30, 10))
        shadow_rect = shadow_text.get_rect(center=(self.screen_width // 2 + 4, title_y + 4))
        self.screen.blit(shadow_text, shadow_rect)
        self.screen.blit(title_text, title_rect)

        # Subtitle
        subtitle_text = self.ui_font.render("A Roguelike Dungeon Crawler", True, GRAY)
        subtitle_rect = subtitle_text.get_rect(center=(self.screen_width // 2, title_y + 80))
        self.screen.blit(subtitle_text, subtitle_rect)

        # Menu options
        menu_y = self.screen_height // 2 + 100

        # Add "Continue" option if save file exists
        if self.save_exists():
            options = ['Continue', 'New Game', 'Options']
        else:
            options = ['New Game', 'Options']

        # Clear and rebuild menu items list for mouse detection
        self.menu_items = []
        mouse_pos = pygame.mouse.get_pos()

        for i, option in enumerate(options):
            is_selected = self.main_menu_selected == i

            # Render text first to get its size
            text = self.ui_font.render(option, True, WHITE)  # Always white for now
            text_rect = text.get_rect(center=(self.screen_width // 2, menu_y + (i * 80)))

            # Create clickable box with padding
            padding = 20
            box_x = text_rect.x - padding
            box_y = text_rect.y - padding
            box_width = text_rect.width + (padding * 2)
            box_height = text_rect.height + (padding * 2)
            box_rect = pygame.Rect(box_x, box_y, box_width, box_height)

            # Store for click detection
            self.menu_items.append((box_rect, i))

            # Check if mouse is hovering
            is_hovering = box_rect.collidepoint(mouse_pos)

            # Draw selection/hover box
            if is_selected or is_hovering:
                bg_color = (80, 60, 30) if is_hovering else (60, 50, 30)
                border_color = GOLD
                pygame.draw.rect(self.screen, bg_color, box_rect, border_radius=5)
                pygame.draw.rect(self.screen, border_color, box_rect, 3, border_radius=5)

                # Text color changes on selection/hover
                color = GOLD
            else:
                color = GRAY

            # Re-render with correct color
            text = self.ui_font.render(option, True, color)
            self.screen.blit(text, text_rect)

        # Footer
        footer_text = self.small_font.render("Click or W/S: Select  |  ENTER: Choose  |  ESC: Quit", True, DARK_GRAY)
        footer_rect = footer_text.get_rect(center=(self.screen_width // 2, self.screen_height - 50))
        self.screen.blit(footer_text, footer_rect)

    def draw_options_menu(self):
        """Draw the options menu screen"""
        self.screen.fill(BLACK)

        # Draw background if loaded
        if self.menu_background:
            self.screen.blit(self.menu_background, (0, 0))
            overlay = pygame.Surface((self.screen_width, self.screen_height))
            overlay.set_alpha(120)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))

        # Title
        title_y = self.screen_height // 4
        title_text = self.title_font.render("OPTIONS", True, GOLD)
        title_rect = title_text.get_rect(center=(self.screen_width // 2, title_y))
        shadow_text = self.title_font.render("OPTIONS", True, (40, 30, 10))
        shadow_rect = shadow_text.get_rect(center=(self.screen_width // 2 + 3, title_y + 3))
        self.screen.blit(shadow_text, shadow_rect)
        self.screen.blit(title_text, title_rect)

        # Options
        menu_y = self.screen_height // 2

        # Walking Animation toggle
        options = [
            ("Walking Animation", "Bobbing" if self.walk_bobbing_enabled else "Smooth"),
            ("Back to Main Menu", "")
        ]

        for i, (label, value) in enumerate(options):
            is_selected = self.options_selected == i

            # Create display text
            if value:
                display_text = f"{label}: {value}"
            else:
                display_text = label

            color = GOLD if is_selected else GRAY
            text = self.ui_font.render(display_text, True, color)
            text_rect = text.get_rect(center=(self.screen_width // 2, menu_y + (i * 80)))

            if is_selected:
                padding = 20
                box_x = text_rect.x - padding
                box_y = text_rect.y - padding
                box_width = text_rect.width + (padding * 2)
                box_height = text_rect.height + (padding * 2)
                pygame.draw.rect(self.screen, (60, 50, 30), (box_x, box_y, box_width, box_height), border_radius=5)
                pygame.draw.rect(self.screen, GOLD, (box_x, box_y, box_width, box_height), 3, border_radius=5)

            self.screen.blit(text, text_rect)

        # Footer
        footer_text = self.small_font.render("W/S: Navigate  |  A/D or ENTER: Toggle  |  ESC: Back", True, DARK_GRAY)
        footer_rect = footer_text.get_rect(center=(self.screen_width // 2, self.screen_height - 50))
        self.screen.blit(footer_text, footer_rect)

    def draw_dialogue_screen(self):
        """Draw the dialogue screen with NPC"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(220)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        box_width = min(900, int(self.screen_width * 0.7))
        box_height = min(600, int(self.screen_height * 0.6))
        box_x = (self.screen_width - box_width) // 2
        box_y = (self.screen_height - box_height) // 2

        pygame.draw.rect(self.screen, (20, 20, 30), (box_x, box_y, box_width, box_height), border_radius=10)
        pygame.draw.rect(self.screen, CYAN, (box_x, box_y, box_width, box_height), 3, border_radius=10)

        # NPC Name and Type
        npc = self.current_npc
        title_surface = self.large_font.render(npc.name, True, GOLD)
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, box_y + 40))
        self.screen.blit(title_surface, title_rect)

        type_surface = self.font.render(f"[{npc.type.replace('_', ' ').title()}]", True, GRAY)
        type_rect = type_surface.get_rect(center=(self.screen_width // 2, box_y + 75))
        self.screen.blit(type_surface, type_rect)

        # Dialogue text
        dialogue_y = box_y + 120
        for i, line in enumerate(npc.dialogue):
            self.draw_text(line, box_x + 50, dialogue_y + (i * 35), WHITE, self.font)

        # Options - as clickable buttons
        options_y = box_y + box_height - 200
        pygame.draw.line(self.screen, GRAY, (box_x + 20, options_y - 10), (box_x + box_width - 20, options_y - 10), 2)

        options = []
        if npc.type == 'merchant':
            options = ['Browse Goods', 'Leave']
        elif npc.type == 'quest_giver':
            options = ['Accept Quest', 'Maybe Later']
        elif npc.type == 'healer':
            options = ['Heal (50 Gold)', 'No Thanks']

        # Clear and rebuild dialogue options for mouse detection
        self.dialogue_options = []
        mouse_pos = pygame.mouse.get_pos()

        button_width = box_width - 140
        button_height = 50
        button_x = box_x + 70

        for i, option in enumerate(options):
            is_selected = self.dialogue_option_selected == i
            button_y = options_y + 20 + (i * 60)

            # Create clickable button
            button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
            self.dialogue_options.append((button_rect, i))

            # Check hover
            is_hovering = button_rect.collidepoint(mouse_pos)

            # Draw button
            if is_selected or is_hovering:
                bg_color = (80, 60, 30) if is_hovering else (60, 50, 30)
                border_color = GOLD
                text_color = GOLD
            else:
                bg_color = (40, 40, 50)
                border_color = CYAN
                text_color = WHITE

            pygame.draw.rect(self.screen, bg_color, button_rect, border_radius=8)
            pygame.draw.rect(self.screen, border_color, button_rect, 2, border_radius=8)

            # Center text in button
            text_surface = self.font.render(option, True, text_color)
            text_rect = text_surface.get_rect(center=button_rect.center)
            self.screen.blit(text_surface, text_rect)

        # Controls
        controls_y = box_y + box_height - 50
        self.draw_text("Click or Arrow Keys to Choose  |  ESC: Leave",
                      box_x + 50, controls_y, GRAY, self.small_font)

    def get_enemy_art(self, enemy_type):
        if enemy_type == 'G':
            return [
                "     ,      ,",
                "    /(.-\"\"-.)\\",
                "    \\/      \\/",
                "     ( o  o )",
                "      \\  T  /"
            ]
        elif enemy_type == 'O':
            return [
                "      ___",
                "   __/   \\__",
                "  ( O   O  )",
                "   \\  <>  /",
                "    |___|"
            ]
        elif enemy_type == 'D':
            return [
                "    /\\___/\\",
                "   ( O   O )",
                "    )  >  (",
                "   /|\\___/|\\",
                "  (_|     |_)"
            ]
        else:  # Skeleton
            return [
                "    .-.",
                "   (o.o)",
                "    |=|",
                "   __|__",
                "  /  |  \\"
            ]

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            # Handle mouse clicks
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    mouse_pos = event.pos
                    if self.game_state == 'main_menu':
                        self.handle_main_menu_mouse_click(mouse_pos)
                    elif self.game_state == 'class_selection':
                        self.handle_class_selection_mouse_click(mouse_pos)
                    elif self.game_state == 'options':
                        self.handle_options_mouse_click(mouse_pos)
                    elif self.game_state == 'playing':
                        if self.dialogue_mode:
                            self.handle_dialogue_mouse_click(mouse_pos)
                        elif self.inventory_mode:
                            self.handle_inventory_mouse_click(mouse_pos)
                        elif self.combat_mode:
                            self.handle_combat_mouse_click(mouse_pos)
                        else:
                            self.handle_gameplay_mouse_click(mouse_pos)

            if event.type == pygame.KEYDOWN:
                # Global controls
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()

                # State-specific controls
                if self.game_state == 'splash':
                    # Skip splash on any key
                    self.game_state = 'main_menu'
                    self.main_menu_selected = 0  # Reset menu selection
                    self.splash_timer = 0
                elif self.game_state == 'main_menu':
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    else:
                        self.handle_main_menu_input(event.key)
                elif self.game_state == 'options':
                    self.handle_options_input(event.key)
                elif self.game_state == 'class_selection':
                    if event.key == pygame.K_ESCAPE:
                        self.game_state = 'main_menu'
                        self.main_menu_selected = 0  # Reset menu selection
                        self.class_selection_mode = False
                    else:
                        self.handle_class_selection_input(event.key)
                elif self.game_state == 'playing':
                    if event.key == pygame.K_ESCAPE:
                        if self.dialogue_mode:
                            self.dialogue_mode = False
                            self.current_npc = None
                        elif self.inventory_mode:
                            self.inventory_mode = False
                        else:
                            self.running = False
                    elif event.key == pygame.K_i:
                        if not self.combat_mode:
                            self.inventory_mode = not self.inventory_mode
                            if self.inventory_mode:
                                # Reset selection when opening
                                self.selected_slot = 'helmet'
                                self.selected_inventory_index = 0
                                self.viewing_equipment = True

                    if self.dialogue_mode:
                        self.handle_dialogue_input(event.key)
                    elif self.inventory_mode:
                        self.handle_inventory_input(event.key)
                    elif self.combat_mode:
                        self.handle_combat_input(event.key)
                    else:
                        # Add key to held keys
                        self.keys_held.add(event.key)

                        # Handle non-movement keys immediately
                        if event.key == pygame.K_p:
                            if self.player.potions > 0:
                                self.player.potions -= 1
                                healed = self.player.heal(50)
                                self.message = f"Healed {healed} HP!"
                                self.message_timer = 120
                            else:
                                self.message = "No potions left!"
                                self.message_timer = 120
                        elif event.key == pygame.K_s and not (event.mod & pygame.KMOD_SHIFT):
                            # Manual save (lowercase 's' only, not Shift+S which might be used for movement)
                            self.save_game()

            if event.type == pygame.KEYUP:
                # Remove key from held keys
                if event.key in self.keys_held:
                    self.keys_held.remove(event.key)

    def update_movement(self):
        """Handle continuous movement based on held keys"""
        if self.combat_mode or not self.keys_held:
            return

        self.move_timer += 1
        if self.move_timer >= MOVE_DELAY:
            self.move_timer = 0

            # Check held keys and move (arrow keys only)
            dx, dy = 0, 0
            if pygame.K_UP in self.keys_held:
                dy = -1
            elif pygame.K_DOWN in self.keys_held:
                dy = 1

            if pygame.K_LEFT in self.keys_held:
                dx = -1
            elif pygame.K_RIGHT in self.keys_held:
                dx = 1

            if dx != 0 or dy != 0:
                self.move_player(dx, dy)

    def update_enemies(self):
        """Update all enemy AI and movement"""
        if self.combat_mode:
            return

        for monster_data in self.current_room.monsters:
            monster = monster_data['instance']
            current_x = monster_data['x']
            current_y = monster_data['y']

            # Update AI state based on player distance
            monster.update(self.player.x, self.player.y, current_x, current_y)

            # Move if pursuing
            if monster.state == 'pursuing':
                new_x, new_y = monster.get_move_towards(
                    self.player.x, self.player.y,
                    current_x, current_y,
                    self.current_room
                )

                # Update position if it changed
                if new_x != current_x or new_y != current_y:
                    monster_data['x'] = new_x
                    monster_data['y'] = new_y

                    # Check if monster reached player
                    if new_x == self.player.x and new_y == self.player.y:
                        self.start_combat(monster_data)
                        return  # Exit immediately, only one combat at a time

    def update_interpolation(self):
        """Update smooth movement interpolation for player and monsters"""
        if not self.player:
            return

        # Interpolate player position
        self.player.display_x += (self.player.x - self.player.display_x) * self.player.interpolation_speed
        self.player.display_y += (self.player.y - self.player.display_y) * self.player.interpolation_speed

        # Update walking animation
        if self.player.is_moving:
            # Advance the walk cycle
            self.player.walk_cycle += self.player.walk_bob_speed

            # Check if player has reached their destination (within 0.1 tiles)
            distance = abs(self.player.x - self.player.display_x) + abs(self.player.y - self.player.display_y)
            if distance < 0.1:
                self.player.is_moving = False
                self.player.walk_cycle = 0.0  # Reset to neutral position
        else:
            # Slowly return to neutral position when not moving
            self.player.walk_cycle *= 0.8

        # Interpolate monster positions
        for monster_data in self.current_room.monsters:
            monster = monster_data['instance']
            target_x = monster_data['x']
            target_y = monster_data['y']

            monster.display_x += (target_x - monster.display_x) * monster.interpolation_speed
            monster.display_y += (target_y - monster.display_y) * monster.interpolation_speed

    def draw_button(self, x, y, width, height, text, color, hover=False, text_color=None):
        """Draw a clickable button and return its rect"""
        button_color = tuple(min(c + 30, 255) for c in color) if hover else color
        border_color = tuple(min(c + 50, 255) for c in color)

        rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, button_color, rect, border_radius=4)
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=4)

        # Draw text centered
        final_text_color = text_color if text_color is not None else WHITE
        text_surface = self.small_font.render(text, True, final_text_color)
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)

        return rect

    def handle_combat_mouse_click(self, mouse_pos):
        """Handle mouse clicks on combat UI buttons"""
        # Check which button was clicked
        for button_name, button_rect in self.combat_buttons.items():
            if button_rect and button_rect.collidepoint(mouse_pos):
                # Handle execute button
                if button_name == 'execute' and self.combat_phase == 'allocating':
                    # Check if all AP is allocated
                    total = self.player.ap_attack + self.player.ap_defense + self.player.ap_reserve
                    if total == self.player.current_ap:
                        self.combat_phase = 'resolving'
                        self.resolve_combat_turn()
                    else:
                        self.message = f"Must allocate all {self.player.current_ap} AP!"
                        self.message_timer = 60
                    return

                # Handle continue/next turn buttons
                if button_name in ['continue', 'next_turn'] and self.combat_phase == 'resolving':
                    if not self.current_enemy or not self.current_enemy.is_alive() or self.player.hp <= 0:
                        # Victory or defeat - exit combat
                        self.combat_mode = False
                        self.combat_messages = []
                    else:
                        # Continue to next turn
                        self.combat_phase = 'allocating'
                        self.combat_messages = []
                    return

                # Handle AP allocation buttons (only in allocating phase)
                if self.combat_phase != 'allocating':
                    return

                # Parse button name (e.g., 'attack_plus')
                if '_' in button_name:
                    parts = button_name.split('_')
                    ap_type = parts[0]  # attack, defense, or reserve
                    action = parts[1]  # plus or minus

                    # Perform the action
                    if ap_type == 'attack':
                        if action == 'plus':
                            if self.player.ap_attack < self.player.current_ap - self.player.ap_defense - self.player.ap_reserve:
                                self.player.ap_attack += 1
                        else:  # minus
                            if self.player.ap_attack > 0:
                                self.player.ap_attack -= 1
                    elif ap_type == 'defense':
                        if action == 'plus':
                            if self.player.ap_defense < self.player.current_ap - self.player.ap_attack - self.player.ap_reserve:
                                self.player.ap_defense += 1
                        else:  # minus
                            if self.player.ap_defense > 0:
                                self.player.ap_defense -= 1
                    elif ap_type == 'reserve':
                        if action == 'plus':
                            if self.player.ap_reserve < self.player.current_ap - self.player.ap_attack - self.player.ap_defense:
                                self.player.ap_reserve += 1
                        else:  # minus
                            if self.player.ap_reserve > 0:
                                self.player.ap_reserve -= 1
                break

    def handle_gameplay_mouse_click(self, mouse_pos):
        """Handle mouse clicks during gameplay for click-to-move"""
        # Convert screen coordinates to grid coordinates
        game_area_width = self.screen_width - self.sidebar_width

        # Check if click is in sidebar (check for button clicks)
        if mouse_pos[0] >= game_area_width:
            # Check sidebar buttons
            if hasattr(self, 'sidebar_buttons'):
                for button_name, button_rect in self.sidebar_buttons.items():
                    if button_rect and button_rect.collidepoint(mouse_pos):
                        if button_name == 'inventory' and not self.combat_mode:
                            self.inventory_mode = not self.inventory_mode
                            if self.inventory_mode:
                                # Reset selection when opening
                                self.selected_slot = 'helmet'
                                self.selected_inventory_index = 0
                                self.viewing_equipment = True
            return

        # Calculate grid position from mouse click
        grid_x = mouse_pos[0] // self.cell_size
        grid_y = mouse_pos[1] // self.cell_size

        # Make sure it's within bounds
        if 0 <= grid_x < self.room_width and 0 <= grid_y < self.room_height:
            # Calculate direction to move (one step toward clicked tile)
            dx = 0
            dy = 0

            if grid_x < self.player.x:
                dx = -1
            elif grid_x > self.player.x:
                dx = 1

            if grid_y < self.player.y:
                dy = -1
            elif grid_y > self.player.y:
                dy = 1

            # Attempt to move one step in that direction
            if dx != 0 or dy != 0:
                self.move_player(dx, dy)

    def handle_combat_input(self, key):
        """Handle AP allocation during combat"""

        # Handle resolving phase - viewing results
        if self.combat_phase == 'resolving':
            if key == pygame.K_SPACE or key == pygame.K_RETURN:
                # Check if combat is over
                if not self.current_enemy or not self.current_enemy.is_alive():
                    # Victory - exit combat
                    self.combat_mode = False
                    self.combat_messages = []
                    return
                elif self.player.hp <= 0:
                    # Defeat
                    self.game_over()
                    return
                else:
                    # Continue to next turn
                    self.combat_messages = []
                    self.combat_phase = 'allocating'
            return

        # Handle allocation phase
        if self.combat_phase != 'allocating':
            return

        # Controls: W/S for attack, A/D for defense, Q/E for reserve
        if key == pygame.K_w:
            # Increase attack
            if self.player.ap_attack < self.player.current_ap - self.player.ap_defense - self.player.ap_reserve:
                self.player.ap_attack += 1
        elif key == pygame.K_s:
            # Decrease attack
            if self.player.ap_attack > 0:
                self.player.ap_attack -= 1

        elif key == pygame.K_d:
            # Increase defense
            if self.player.ap_defense < self.player.current_ap - self.player.ap_attack - self.player.ap_reserve:
                self.player.ap_defense += 1
        elif key == pygame.K_a:
            # Decrease defense
            if self.player.ap_defense > 0:
                self.player.ap_defense -= 1

        elif key == pygame.K_e:
            # Increase reserve
            if self.player.ap_reserve < self.player.current_ap - self.player.ap_attack - self.player.ap_defense:
                self.player.ap_reserve += 1
        elif key == pygame.K_q:
            # Decrease reserve
            if self.player.ap_reserve > 0:
                self.player.ap_reserve -= 1

        elif key == pygame.K_SPACE or key == pygame.K_RETURN:
            # Confirm allocation and resolve turn
            total = self.player.ap_attack + self.player.ap_defense + self.player.ap_reserve
            if total == self.player.current_ap:
                self.combat_phase = 'resolving'
                self.resolve_combat_turn()
            else:
                self.message = f"Must allocate all {self.player.current_ap} AP!"
                self.message_timer = 60

    def handle_class_selection_input(self, key):
        """Handle keyboard input in class selection screen for 2x2 grid"""
        current_row = self.selected_class_index // 2
        current_col = self.selected_class_index % 2

        if key == pygame.K_UP:
            # Move up
            new_row = (current_row - 1) % 2
            self.selected_class_index = new_row * 2 + current_col
        elif key == pygame.K_DOWN:
            # Move down
            new_row = (current_row + 1) % 2
            self.selected_class_index = new_row * 2 + current_col
        elif key == pygame.K_LEFT:
            # Move left
            new_col = (current_col - 1) % 2
            self.selected_class_index = current_row * 2 + new_col
        elif key == pygame.K_RIGHT:
            # Move right
            new_col = (current_col + 1) % 2
            self.selected_class_index = current_row * 2 + new_col
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            # Confirm class selection and start new game
            selected_class = self.available_classes[self.selected_class_index]

            # Reset game state for new game
            self.room_number = 1
            self.player = Player(selected_class)
            self.combat_mode = False
            self.current_enemy = None
            self.dialogue_mode = False
            self.current_npc = None

            self.class_selection_mode = False
            self.game_state = 'playing'
            self.new_room()

    def handle_class_selection_mouse_click(self, mouse_pos):
        """Handle mouse clicks on class selection"""
        for box_rect, index in self.class_boxes:
            if box_rect.collidepoint(mouse_pos):
                self.selected_class_index = index
                # Trigger selection (same as pressing Enter)
                selected_class = self.available_classes[index]

                # Reset game state for new game
                self.room_number = 1
                self.player = Player(selected_class)
                self.combat_mode = False
                self.current_enemy = None
                self.dialogue_mode = False
                self.current_npc = None

                self.class_selection_mode = False
                self.game_state = 'playing'
                self.new_room()
                break

    def handle_main_menu_input(self, key):
        """Handle keyboard input in main menu"""
        # Get number of menu options based on whether save exists
        num_options = 3 if self.save_exists() else 2

        if key == pygame.K_UP:
            self.main_menu_selected = (self.main_menu_selected - 1) % num_options
        elif key == pygame.K_DOWN:
            self.main_menu_selected = (self.main_menu_selected + 1) % num_options
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            has_save = self.save_exists()

            # Handle menu selection based on whether save exists
            if has_save:
                if self.main_menu_selected == 0:  # Continue
                    if self.load_game():
                        self.game_state = 'playing'
                elif self.main_menu_selected == 1:  # New Game
                    self.game_state = 'class_selection'
                    self.class_selection_mode = True
                elif self.main_menu_selected == 2:  # Options
                    self.game_state = 'options'
                    self.options_selected = 0
            else:
                if self.main_menu_selected == 0:  # New Game
                    self.game_state = 'class_selection'
                    self.class_selection_mode = True
                elif self.main_menu_selected == 1:  # Options
                    self.game_state = 'options'
                    self.options_selected = 0

    def handle_main_menu_mouse_click(self, mouse_pos):
        """Handle mouse clicks on main menu"""
        for box_rect, index in self.menu_items:
            if box_rect.collidepoint(mouse_pos):
                self.main_menu_selected = index
                # Trigger the selection
                has_save = self.save_exists()

                if has_save:
                    if index == 0:  # Continue
                        if self.load_game():
                            self.game_state = 'playing'
                    elif index == 1:  # New Game
                        self.game_state = 'class_selection'
                        self.class_selection_mode = True
                    elif index == 2:  # Options
                        self.game_state = 'options'
                        self.options_selected = 0
                else:
                    if index == 0:  # New Game
                        self.game_state = 'class_selection'
                        self.class_selection_mode = True
                    elif index == 1:  # Options
                        self.game_state = 'options'
                        self.options_selected = 0
                break

    def handle_options_input(self, key):
        """Handle keyboard input in options menu"""
        num_options = 2  # Walking animation + Back

        if key == pygame.K_UP:
            self.options_selected = (self.options_selected - 1) % num_options
        elif key == pygame.K_DOWN:
            self.options_selected = (self.options_selected + 1) % num_options
        elif key == pygame.K_RETURN or key == pygame.K_SPACE or key == pygame.K_LEFT or key == pygame.K_RIGHT:
            if self.options_selected == 0:  # Walking Animation
                self.walk_bobbing_enabled = not self.walk_bobbing_enabled
            elif self.options_selected == 1:  # Back to Main Menu
                self.game_state = 'main_menu'
                self.main_menu_selected = 0  # Reset menu selection
        elif key == pygame.K_ESCAPE:
            self.game_state = 'main_menu'
            self.main_menu_selected = 0  # Reset menu selection

    def handle_dialogue_input(self, key):
        """Handle keyboard input in dialogue screen"""
        npc = self.current_npc
        max_options = 2  # Most NPCs have 2 options

        if key == pygame.K_UP:
            self.dialogue_option_selected = (self.dialogue_option_selected - 1) % max_options
        elif key == pygame.K_DOWN:
            self.dialogue_option_selected = (self.dialogue_option_selected + 1) % max_options
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            # Handle option selection
            if self.dialogue_option_selected == 0:
                # Option 1 - Main action
                if npc.type == 'merchant':
                    self.message = "Merchant shop coming soon!"
                    self.message_timer = 120
                elif npc.type == 'quest_giver':
                    self.message = "Quest accepted! (Quest system in progress)"
                    self.message_timer = 120
                elif npc.type == 'healer':
                    if self.player.gold >= 50:
                        self.player.gold -= 50
                        self.player.hp = self.player.max_hp
                        self.message = "You feel refreshed! HP fully restored."
                        self.message_timer = 120
                    else:
                        self.message = "Not enough gold!"
                        self.message_timer = 120
                self.dialogue_mode = False
                self.current_npc = None
            else:
                # Option 2 - Leave
                self.dialogue_mode = False
                self.current_npc = None

    def handle_dialogue_mouse_click(self, mouse_pos):
        """Handle mouse clicks on dialogue buttons"""
        for button_rect, index in self.dialogue_options:
            if button_rect.collidepoint(mouse_pos):
                self.dialogue_option_selected = index
                npc = self.current_npc

                # Trigger the selection
                if index == 0:
                    # Option 1 - Main action
                    if npc.type == 'merchant':
                        self.message = "Merchant shop coming soon!"
                        self.message_timer = 120
                    elif npc.type == 'quest_giver':
                        self.message = "Quest accepted! (Quest system in progress)"
                        self.message_timer = 120
                    elif npc.type == 'healer':
                        if self.player.gold >= 50:
                            self.player.gold -= 50
                            self.player.hp = self.player.max_hp
                            self.message = "You feel refreshed! HP fully restored."
                            self.message_timer = 120
                        else:
                            self.message = "Not enough gold!"
                            self.message_timer = 120
                    self.dialogue_mode = False
                    self.current_npc = None
                else:
                    # Option 2 - Leave
                    self.dialogue_mode = False
                    self.current_npc = None
                break

    def handle_inventory_mouse_click(self, mouse_pos):
        """Handle mouse clicks on inventory screen"""
        # Check close button first
        if hasattr(self, 'inventory_buttons'):
            for button_name, button_rect in self.inventory_buttons.items():
                if button_rect and button_rect.collidepoint(mouse_pos):
                    if button_name == 'close':
                        self.inventory_mode = False
                        return

        # Check equipment slots
        for slot, rect in self.equipment_rects.items():
            if rect.collidepoint(mouse_pos):
                # Switch to equipment view and select this slot
                self.viewing_equipment = True
                self.selected_slot = slot

                # If slot has item, unequip it on second click (double-click effect)
                if self.player.equipment[slot] is not None:
                    # Check if already selected - if so, unequip
                    if self.selected_slot == slot and self.viewing_equipment:
                        # Unequip using the Player method
                        if self.player.unequip_item(slot):
                            self.message = f"Unequipped {slot}!"
                            self.message_timer = 120
                        else:
                            self.message = "Inventory full!"
                            self.message_timer = 120
                return

        # Check inventory items
        for item_rect, index in self.inventory_rects:
            if item_rect.collidepoint(mouse_pos):
                # Switch to inventory view and select this item
                self.viewing_equipment = False
                self.selected_inventory_index = index

                # Try to equip the item on click using the Player method
                if 0 <= index < len(self.player.inventory):
                    item = self.player.inventory[index]
                    if self.player.equip_item(item):
                        self.message = f"Equipped {item.name}!"
                        self.message_timer = 120
                        # Adjust selection if inventory is now smaller
                        if self.selected_inventory_index >= len(self.player.inventory):
                            self.selected_inventory_index = max(0, len(self.player.inventory) - 1)
                return

    def handle_options_mouse_click(self, mouse_pos):
        """Handle mouse clicks on options menu"""
        # TODO: Implement clickable options
        pass

    def handle_inventory_input(self, key):
        """Handle keyboard input in inventory screen"""
        equipment_slots = ['helmet', 'shoulders', 'chest', 'gloves', 'legs', 'boots', 'weapon', 'shield']

        if key == pygame.K_TAB:
            # Switch between equipment and inventory view
            self.viewing_equipment = not self.viewing_equipment
            if not self.viewing_equipment:
                self.selected_inventory_index = min(self.selected_inventory_index, max(0, len(self.player.inventory) - 1))

        elif key == pygame.K_UP:
            # Move selection up
            if self.viewing_equipment:
                current_index = equipment_slots.index(self.selected_slot)
                new_index = (current_index - 1) % len(equipment_slots)
                self.selected_slot = equipment_slots[new_index]
            else:
                if self.player.inventory:
                    self.selected_inventory_index = (self.selected_inventory_index - 1) % len(self.player.inventory)

        elif key == pygame.K_DOWN:
            # Move selection down
            if self.viewing_equipment:
                current_index = equipment_slots.index(self.selected_slot)
                new_index = (current_index + 1) % len(equipment_slots)
                self.selected_slot = equipment_slots[new_index]
            else:
                if self.player.inventory:
                    self.selected_inventory_index = (self.selected_inventory_index + 1) % len(self.player.inventory)

        elif key == pygame.K_e:
            # Equip item from inventory
            if not self.viewing_equipment and self.player.inventory:
                if 0 <= self.selected_inventory_index < len(self.player.inventory):
                    item = self.player.inventory[self.selected_inventory_index]
                    if self.player.equip_item(item):
                        self.message = f"Equipped {item.name}!"
                        self.message_timer = 120
                        # Adjust selection if inventory is now smaller
                        if self.selected_inventory_index >= len(self.player.inventory):
                            self.selected_inventory_index = max(0, len(self.player.inventory) - 1)

        elif key == pygame.K_u:
            # Unequip item
            if self.viewing_equipment:
                if self.player.unequip_item(self.selected_slot):
                    self.message = f"Unequipped {self.selected_slot}!"
                    self.message_timer = 120
                else:
                    if self.player.equipment[self.selected_slot] is None:
                        self.message = "Nothing equipped in this slot!"
                    else:
                        self.message = "Inventory full!"
                    self.message_timer = 120

    def move_player(self, dx, dy):
        new_x = self.player.x + dx
        new_y = self.player.y + dy

        # Check for exit
        if (new_x, new_y) == self.current_room.exit_pos:
            self.room_number += 1
            self.new_room()
            # Auto-save when entering new room
            self.save_game()
            return

        # Check for NPCs (opens dialogue)
        npc = self.current_room.get_npc_at(new_x, new_y)
        if npc:
            self.open_dialogue(npc)
            return

        # Check for monsters
        monster_pos = self.current_room.get_monster_at(new_x, new_y)
        if monster_pos:
            self.start_combat(monster_pos)
            return

        # Check for treasure (pick up without stopping)
        treasure = self.current_room.get_treasure_at(new_x, new_y)
        if treasure:
            gold = random.randint(10, 50)
            self.player.gold += gold
            self.current_room.remove_treasure(treasure)
            self.message = f"Found {gold} gold!"
            self.message_timer = 120

        # Check for potions (pick up without stopping)
        potion = self.current_room.get_potion_at(new_x, new_y)
        if potion:
            self.player.potions += 1
            self.current_room.remove_potion(potion)
            self.message = "Found a health potion!"
            self.message_timer = 120

        # Normal movement
        if self.current_room.is_walkable(new_x, new_y):
            self.player.x = new_x
            self.player.y = new_y
            self.player.is_moving = True  # Trigger walking animation
            self.message = ""
            self.message_timer = 0
        else:
            self.message = "Can't walk through walls!"
            self.message_timer = 60

    def open_dialogue(self, npc):
        """Open dialogue screen with NPC"""
        self.current_npc = npc
        self.dialogue_mode = True
        self.dialogue_option_selected = 0
        npc.has_talked = True

    def start_combat(self, monster_pos):
        # Use the pre-initialized monster instance
        self.current_enemy = monster_pos['instance']
        self.current_enemy_data = monster_pos  # Store reference for removal later
        self.combat_mode = True
        self.combat_phase = 'allocating'

        # Reset AP for both combatants
        self.player.reset_ap_for_turn()
        self.current_enemy.reset_ap_for_turn()

        self.message = f"A {self.current_enemy.name} appears! Allocate your Action Points!"
        self.message_timer = 180
        self.combat_messages = []

    def resolve_combat_turn(self):
        """Resolve a turn of AP-based combat"""
        enemy = self.current_enemy

        # Enemy AI allocates its AP
        player_hp_percent = self.player.hp / self.player.max_hp
        enemy_hp_percent = enemy.hp / enemy.max_hp
        enemy.allocate_ap_ai(player_hp_percent, enemy_hp_percent)

        # Calculate damage values
        player_attack_damage = self.player.get_attack_damage()
        player_defense_value = self.player.get_defense_value()
        enemy_attack_damage = enemy.get_attack_damage()
        enemy_defense_value = enemy.get_defense_value()

        # Resolve damage (simultaneous)
        damage_to_enemy = max(0, player_attack_damage - enemy_defense_value)
        damage_to_player = max(0, enemy_attack_damage - player_defense_value)

        # Apply damage
        enemy.take_damage(damage_to_enemy)
        self.player.hp -= damage_to_player

        # Build combat messages
        self.combat_messages = []

        # Show allocations
        self.combat_messages.append(f"You: {self.player.ap_attack} ATK, {self.player.ap_defense} DEF, {self.player.ap_reserve} RSV")
        self.combat_messages.append(f"{enemy.name}: {enemy.ap_attack} ATK, {enemy.ap_defense} DEF, {enemy.ap_reserve} RSV")
        self.combat_messages.append("---")

        # Show damage dealt
        if damage_to_enemy > 0:
            self.combat_messages.append(f"You deal {damage_to_enemy} damage!")
        else:
            self.combat_messages.append("Enemy blocked your attack!")

        if damage_to_player > 0:
            self.combat_messages.append(f"{enemy.name} deals {damage_to_player} damage!")
        else:
            self.combat_messages.append("You blocked the attack!")

        # Finalize turn (bank reserved AP)
        self.player.finalize_turn()
        enemy.finalize_turn()

        # Check for victory/defeat
        if not enemy.is_alive():
            self.player.gain_exp(enemy.exp_reward)
            self.player.gold += enemy.gold_reward
            self.combat_messages.append("---")
            self.combat_messages.append(f"VICTORY! +{enemy.exp_reward} EXP, +{enemy.gold_reward} gold!")

            # Chance to drop loot
            tier_drop_chance = {'tier1': 0.3, 'tier2': 0.45, 'tier3': 0.6, 'tier4': 0.8}
            drop_chance = tier_drop_chance.get(enemy.tier, 0.3)

            if random.random() < drop_chance:
                loot_item = generate_loot_item(self.room_number, enemy.tier)
                if self.player.add_to_inventory(loot_item):
                    self.combat_messages.append(f"Found {loot_item.name}!")
                else:
                    self.combat_messages.append("Inventory full, loot lost!")

            if self.player.exp == 0:  # Just leveled up
                self.combat_messages.append("LEVEL UP!")

            # Remove monster from room
            self.current_room.remove_monster(self.current_enemy_data)
            # Stay in resolving phase to show results
            return

        if self.player.hp <= 0:
            # Stay in resolving phase to show defeat message
            self.combat_messages.append("---")
            self.combat_messages.append("DEFEAT!")
            return

        # Prepare for next turn
        self.player.reset_ap_for_turn()
        enemy.reset_ap_for_turn()

    def game_over(self):
        self.screen.fill(BLACK)

        center_x = self.screen_width // 2
        y = self.screen_height // 3

        text = "GAME OVER"
        text_surface = self.large_font.render(text, True, RED)
        text_rect = text_surface.get_rect(center=(center_x, y))
        self.screen.blit(text_surface, text_rect)
        y += 100

        text = f"Final Level: {self.player.level}"
        text_surface = self.font.render(text, True, WHITE)
        text_rect = text_surface.get_rect(center=(center_x, y))
        self.screen.blit(text_surface, text_rect)
        y += 40

        text = f"Gold Collected: {self.player.gold}"
        text_surface = self.font.render(text, True, GOLD)
        text_rect = text_surface.get_rect(center=(center_x, y))
        self.screen.blit(text_surface, text_rect)
        y += 40

        text = f"Rooms Cleared: {self.room_number - 1}"
        text_surface = self.font.render(text, True, CYAN)
        text_rect = text_surface.get_rect(center=(center_x, y))
        self.screen.blit(text_surface, text_rect)
        y += 100

        text = "Press ESC to exit"
        text_surface = self.font.render(text, True, GRAY)
        text_rect = text_surface.get_rect(center=(center_x, y))
        self.screen.blit(text_surface, text_rect)

        pygame.display.flip()

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                    self.running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        waiting = False
                        self.running = False

    def run(self):
        # Don't create room yet - wait for class selection

        while self.running:
            self.clock.tick(FPS)
            self.handle_events()

            # State-based rendering and updates
            if self.game_state == 'splash':
                # Splash screen
                self.draw_splash_screen()
                self.splash_timer -= 1
                if self.splash_timer <= 0:
                    self.game_state = 'main_menu'
            elif self.game_state == 'main_menu':
                # Main menu
                self.draw_main_menu()
            elif self.game_state == 'options':
                # Options menu
                self.draw_options_menu()
            elif self.game_state == 'class_selection':
                # Class selection screen - no game updates
                self.screen.fill(BLACK)
                self.draw_class_selection_screen()
            elif self.game_state == 'playing':
                # Normal gameplay
                self.update_movement()  # Handle continuous movement
                self.update_enemies()  # Update enemy AI and movement
                self.update_interpolation()  # Update smooth movement

                # Update timers
                if self.message_timer > 0:
                    self.message_timer -= 1

                self.animation_frame += 1

                # Draw everything
                self.screen.fill(BLACK)
                self.draw_room()
                self.draw_sidebar()

                if self.combat_mode:
                    self.draw_combat_overlay()

                if self.inventory_mode:
                    self.draw_inventory_screen()

                if self.dialogue_mode:
                    self.draw_dialogue_screen()

            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
