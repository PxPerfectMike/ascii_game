#!/usr/bin/env python3
"""
ASCII Dungeon Crawler - Windowed Edition
A complete dungeon crawler with a dedicated game window
"""

import pygame
import random
import sys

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
CELL_SIZE = 20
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

class Player:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.hp = 100
        self.max_hp = 100
        self.attack = 10
        self.defense = 5
        self.gold = 0
        self.level = 1
        self.exp = 0
        self.exp_to_level = 100
        self.potions = 3

    def take_damage(self, damage):
        actual_damage = max(1, damage - self.defense)
        self.hp -= actual_damage
        return actual_damage

    def heal(self, amount):
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp

    def gain_exp(self, amount):
        self.exp += amount
        if self.exp >= self.exp_to_level:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.exp = 0
        self.exp_to_level = int(self.exp_to_level * 1.5)
        self.max_hp += 20
        self.hp = self.max_hp
        self.attack += 5
        self.defense += 2
        return True

class Monster:
    def __init__(self, monster_type, level):
        self.type = monster_type
        self.level = level

        if monster_type == 'G':
            self.name = "Goblin"
            self.hp = 30 + (level * 10)
            self.max_hp = self.hp
            self.attack = 5 + (level * 2)
            self.exp_reward = 20
            self.gold_reward = random.randint(5, 15)
        elif monster_type == 'O':
            self.name = "Orc"
            self.hp = 50 + (level * 15)
            self.max_hp = self.hp
            self.attack = 8 + (level * 3)
            self.exp_reward = 35
            self.gold_reward = random.randint(10, 25)
        elif monster_type == 'D':
            self.name = "Dragon"
            self.hp = 100 + (level * 30)
            self.max_hp = self.hp
            self.attack = 15 + (level * 5)
            self.exp_reward = 100
            self.gold_reward = random.randint(50, 100)
        else:  # Skeleton
            self.name = "Skeleton"
            self.hp = 40 + (level * 12)
            self.max_hp = self.hp
            self.attack = 7 + (level * 3)
            self.exp_reward = 25
            self.gold_reward = random.randint(8, 20)

    def take_damage(self, damage):
        self.hp -= damage
        return damage

    def is_alive(self):
        return self.hp > 0

class Room:
    def __init__(self, width=ROOM_WIDTH, height=ROOM_HEIGHT):
        self.width = width
        self.height = height
        self.map = [[WALL for _ in range(width)] for _ in range(height)]
        self.monsters = []
        self.treasures = []
        self.potions = []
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
            self.add_random_item('monster')

        # Add treasure
        num_treasure = random.randint(5, 10)
        for _ in range(num_treasure):
            self.add_random_item('treasure')

        # Add potions
        num_potions = random.randint(3, 6)
        for _ in range(num_potions):
            self.add_random_item('potion')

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

    def add_random_item(self, item_type):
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
                    self.monsters.append({'x': x, 'y': y})
                elif item_type == 'treasure':
                    self.treasures.append({'x': x, 'y': y})
                elif item_type == 'potion':
                    self.potions.append({'x': x, 'y': y})
                return True
        return False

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
        # Get screen info and start in fullscreen
        display_info = pygame.display.Info()
        self.screen_width = display_info.current_w
        self.screen_height = display_info.current_h

        # Calculate optimal sizes based on screen
        self.sidebar_width = max(400, int(self.screen_width * 0.25))
        game_area_width = self.screen_width - self.sidebar_width

        # Calculate cell size and room dimensions to fit screen
        self.cell_size = max(16, min(32, self.screen_height // 36))
        self.room_width = game_area_width // self.cell_size
        self.room_height = self.screen_height // self.cell_size

        # Start in fullscreen by default (toggle with F11 for development)
        self.fullscreen = True
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))

        pygame.display.set_caption("Dungeon Crawler")
        self.clock = pygame.time.Clock()

        # Create fonts scaled to screen
        font_scale = self.screen_height / 1080  # Scale based on 1080p
        self.font = pygame.font.Font(None, int(28 * font_scale))
        self.large_font = pygame.font.Font(None, int(48 * font_scale))
        self.small_font = pygame.font.Font(None, int(22 * font_scale))

        self.player = Player()
        self.current_room = None
        self.room_number = 1
        self.running = True
        self.message = "Welcome! Find the exit to progress."
        self.combat_mode = False
        self.current_enemy = None
        self.message_timer = 0
        self.animation_frame = 0

        # Movement system
        self.move_timer = 0
        self.keys_held = set()

    def new_room(self):
        self.current_room = Room(self.room_width, self.room_height)
        # Place player in first room
        if self.current_room.rooms:
            first_room = self.current_room.rooms[0]
            self.player.x = first_room['x'] + first_room['width'] // 2
            self.player.y = first_room['y'] + first_room['height'] // 2
        else:
            # Fallback if no rooms generated
            self.player.x = 2
            self.player.y = self.current_room.height // 2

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

    def draw_room(self):
        # Update visibility before drawing
        self.current_room.update_visibility(self.player.x, self.player.y)

        game_area_width = self.room_width * self.cell_size
        pygame.draw.rect(self.screen, BLACK, (0, 0, game_area_width, self.screen_height))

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
                color = GRAY

                # Determine what to draw (only show items/monsters if visible)
                if x == self.player.x and y == self.player.y:
                    char = PLAYER_SYMBOL
                    color = YELLOW
                elif is_visible and (x, y) == self.current_room.exit_pos:
                    char = DOOR
                    color = CYAN
                elif is_visible and self.current_room.get_monster_at(x, y):
                    char = random.choice(MONSTER_SYMBOLS)
                    color = RED
                elif is_visible and self.current_room.get_treasure_at(x, y):
                    char = TREASURE
                    color = GOLD
                elif is_visible and self.current_room.get_potion_at(x, y):
                    char = POTION
                    color = GREEN
                elif char == WALL:
                    color = BLUE
                elif char == FLOOR:
                    color = DARK_GRAY

                # Apply fog of war dimming effect
                if not is_visible:
                    # Dim the colors for explored but not visible tiles
                    if color == BLUE:
                        color = (color[0] // 3, color[1] // 3, color[2] // 3)
                    elif color == DARK_GRAY:
                        color = (color[0] // 2, color[1] // 2, color[2] // 2)
                    else:
                        color = GRAY

                # Draw floor/background
                if char == FLOOR:
                    bg_color = DARK_GRAY if is_visible else (DARK_GRAY[0] // 2, DARK_GRAY[1] // 2, DARK_GRAY[2] // 2)
                    pygame.draw.rect(self.screen, bg_color, (px, py, self.cell_size, self.cell_size))
                elif char == WALL:
                    if is_visible:
                        pygame.draw.rect(self.screen, DARK_BLUE, (px, py, self.cell_size, self.cell_size))
                        pygame.draw.rect(self.screen, BLUE, (px, py, self.cell_size, self.cell_size), 1)
                    else:
                        # Dimmed wall for explored but not visible
                        dimmed_blue = (DARK_BLUE[0] // 3, DARK_BLUE[1] // 3, DARK_BLUE[2] // 3)
                        dimmed_border = (BLUE[0] // 3, BLUE[1] // 3, BLUE[2] // 3)
                        pygame.draw.rect(self.screen, dimmed_blue, (px, py, self.cell_size, self.cell_size))
                        pygame.draw.rect(self.screen, dimmed_border, (px, py, self.cell_size, self.cell_size), 1)
                else:
                    bg_color = DARK_GRAY if is_visible else (DARK_GRAY[0] // 2, DARK_GRAY[1] // 2, DARK_GRAY[2] // 2)
                    pygame.draw.rect(self.screen, bg_color, (px, py, self.cell_size, self.cell_size))

                # Draw character (only visible items)
                if char != FLOOR and char != WALL:
                    text_surface = self.font.render(char, True, color)
                    text_rect = text_surface.get_rect(center=(px + self.cell_size//2, py + self.cell_size//2))
                    self.screen.blit(text_surface, text_rect)

    def draw_sidebar(self):
        sidebar_x = self.room_width * self.cell_size
        pygame.draw.rect(self.screen, (20, 20, 30), (sidebar_x, 0, self.sidebar_width, self.screen_height))
        pygame.draw.line(self.screen, WHITE, (sidebar_x, 0), (sidebar_x, self.screen_height), 2)

        y_offset = 20
        self.draw_text("DUNGEON CRAWLER", sidebar_x + 20, y_offset, GOLD, self.large_font)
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

        # Controls Section
        y_offset = self.screen_height - 200
        self.draw_text("CONTROLS", sidebar_x + 20, y_offset, GRAY)
        y_offset += 25
        self.draw_text("WASD / Arrows - Move", sidebar_x + 20, y_offset, GRAY, self.small_font)
        y_offset += 20
        self.draw_text("P - Use Potion", sidebar_x + 20, y_offset, GRAY, self.small_font)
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
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        box_width = min(800, int(self.screen_width * 0.6))
        box_height = min(600, int(self.screen_height * 0.7))
        box_x = (self.screen_width - box_width) // 2
        box_y = (self.screen_height - box_height) // 2

        pygame.draw.rect(self.screen, (20, 20, 30), (box_x, box_y, box_width, box_height), border_radius=10)
        pygame.draw.rect(self.screen, RED, (box_x, box_y, box_width, box_height), 3, border_radius=10)

        y = box_y + 20

        title = f"COMBAT - {self.current_enemy.name}!"
        title_surface = self.large_font.render(title, True, RED)
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, y + 20))
        self.screen.blit(title_surface, title_rect)
        y += 70

        enemy_art = self.get_enemy_art(self.current_enemy.type)
        for i, line in enumerate(enemy_art):
            text_surface = self.font.render(line, True, RED)
            text_rect = text_surface.get_rect(center=(self.screen_width // 2, y + (i * 20)))
            self.screen.blit(text_surface, text_rect)
        y += len(enemy_art) * 20 + 30

        self.draw_text(f"{self.current_enemy.name} (Level {self.current_enemy.level})", box_x + 40, y, RED)
        y += 30
        self.draw_hp_bar(box_x + 40, y, box_width - 80, 25, self.current_enemy.hp, self.current_enemy.max_hp, BRIGHT_RED)
        self.draw_text(f"{self.current_enemy.hp}/{self.current_enemy.max_hp}", box_x + 50, y + 3, WHITE, self.small_font)
        self.draw_text(f"ATK: {self.current_enemy.attack}", box_x + box_width - 150, y + 3, ORANGE, self.small_font)
        y += 50

        self.draw_text(f"You (Level {self.player.level})", box_x + 40, y, YELLOW)
        y += 30
        self.draw_hp_bar(box_x + 40, y, box_width - 80, 25, self.player.hp, self.player.max_hp, GREEN)
        self.draw_text(f"{self.player.hp}/{self.player.max_hp}", box_x + 50, y + 3, WHITE, self.small_font)
        self.draw_text(f"ATK: {self.player.attack}", box_x + box_width - 220, y + 3, ORANGE, self.small_font)
        self.draw_text(f"DEF: {self.player.defense}", box_x + box_width - 150, y + 3, BLUE, self.small_font)
        y += 50

        self.draw_text("A - Attack     R - Run     P - Use Potion", box_x + 40, y + 20, WHITE)

        if self.message:
            y += 60
            words = self.message.split()
            lines = []
            current_line = []
            for word in words:
                test_line = ' '.join(current_line + [word])
                if len(test_line) > 50:
                    if current_line:
                        lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    current_line.append(word)
            if current_line:
                lines.append(' '.join(current_line))

            for i, line in enumerate(lines[:3]):
                self.draw_text(line, box_x + 40, y + (i * 22), YELLOW, self.small_font)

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

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_F11:
                    self.toggle_fullscreen()

                if self.combat_mode:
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

            # Check held keys and move
            dx, dy = 0, 0
            if pygame.K_w in self.keys_held or pygame.K_UP in self.keys_held:
                dy = -1
            elif pygame.K_s in self.keys_held or pygame.K_DOWN in self.keys_held:
                dy = 1

            if pygame.K_a in self.keys_held or pygame.K_LEFT in self.keys_held:
                dx = -1
            elif pygame.K_d in self.keys_held or pygame.K_RIGHT in self.keys_held:
                dx = 1

            if dx != 0 or dy != 0:
                self.move_player(dx, dy)

    def handle_combat_input(self, key):
        if key == pygame.K_a:
            self.combat_round('a')
        elif key == pygame.K_r:
            self.combat_round('r')
        elif key == pygame.K_p:
            self.combat_round('p')

    def move_player(self, dx, dy):
        new_x = self.player.x + dx
        new_y = self.player.y + dy

        # Check for exit
        if (new_x, new_y) == self.current_room.exit_pos:
            self.room_number += 1
            self.new_room()
            return

        # Check for monsters
        monster_pos = self.current_room.get_monster_at(new_x, new_y)
        if monster_pos:
            self.start_combat(monster_pos)
            return

        # Check for treasure
        treasure = self.current_room.get_treasure_at(new_x, new_y)
        if treasure:
            gold = random.randint(10, 50)
            self.player.gold += gold
            self.current_room.remove_treasure(treasure)
            self.message = f"Found {gold} gold!"
            self.message_timer = 120
            return

        # Check for potions
        potion = self.current_room.get_potion_at(new_x, new_y)
        if potion:
            self.player.potions += 1
            self.current_room.remove_potion(potion)
            self.message = "Found a health potion!"
            self.message_timer = 120
            return

        # Normal movement
        if self.current_room.is_walkable(new_x, new_y):
            self.player.x = new_x
            self.player.y = new_y
            self.message = ""
            self.message_timer = 0
        else:
            self.message = "Can't walk through walls!"
            self.message_timer = 60

    def start_combat(self, monster_pos):
        monster_type = random.choice(MONSTER_SYMBOLS)
        self.current_enemy = Monster(monster_type, self.room_number)
        self.combat_mode = True
        self.message = f"A {self.current_enemy.name} blocks your path!"
        self.message_timer = 180

    def combat_round(self, action):
        enemy = self.current_enemy

        if action == 'a':  # Attack
            damage = random.randint(self.player.attack - 3, self.player.attack + 3)
            enemy.take_damage(damage)
            self.message = f"You deal {damage} damage!"

            if not enemy.is_alive():
                self.player.gain_exp(enemy.exp_reward)
                self.player.gold += enemy.gold_reward
                self.message = f"Victory! +{enemy.exp_reward} EXP, +{enemy.gold_reward} gold!"

                if self.player.exp == 0:  # Just leveled up
                    self.message += " LEVEL UP!"

                self.message_timer = 180
                self.combat_mode = False

                # Remove monster from room
                for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    monster_pos = self.current_room.get_monster_at(self.player.x + dx, self.player.y + dy)
                    if monster_pos:
                        self.current_room.remove_monster(monster_pos)
                        break
                return

            # Enemy attacks back
            enemy_damage = random.randint(enemy.attack - 2, enemy.attack + 2)
            actual_damage = self.player.take_damage(enemy_damage)
            self.message += f" {enemy.name} deals {actual_damage} damage!"
            self.message_timer = 180

            if self.player.hp <= 0:
                self.game_over()
                return

        elif action == 'r':  # Run
            if random.random() < 0.5:
                self.message = "You escaped!"
                self.message_timer = 120
                self.combat_mode = False
            else:
                enemy_damage = random.randint(enemy.attack - 2, enemy.attack + 2)
                actual_damage = self.player.take_damage(enemy_damage)
                self.message = f"Failed to escape! {enemy.name} deals {actual_damage} damage!"
                self.message_timer = 180

                if self.player.hp <= 0:
                    self.game_over()

        elif action == 'p':  # Potion
            if self.player.potions > 0:
                self.player.potions -= 1
                healed = self.player.heal(50)
                self.message = f"Healed {healed} HP!"

                enemy_damage = random.randint(enemy.attack - 2, enemy.attack + 2)
                actual_damage = self.player.take_damage(enemy_damage)
                self.message += f" {enemy.name} deals {actual_damage} damage!"
                self.message_timer = 180

                if self.player.hp <= 0:
                    self.game_over()
            else:
                self.message = "No potions left!"
                self.message_timer = 120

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
        self.new_room()

        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update_movement()  # Handle continuous movement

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

            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
