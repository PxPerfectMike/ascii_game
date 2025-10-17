#!/usr/bin/env python3
"""
ASCII Dungeon Crawler - A complete game using ASCII art graphics
Navigate dungeons, fight monsters, collect treasure, and level up!
"""

import random
import os
import sys
import time

# Game constants
PLAYER_SYMBOL = '@'
WALL = '#'
FLOOR = '.'
DOOR = '+'
TREASURE = '$'
POTION = '!'
MONSTER_SYMBOLS = ['G', 'O', 'D', 'S']  # Goblin, Orc, Dragon, Skeleton

class Color:
    """ANSI color codes for terminal output"""
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'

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
    def __init__(self, width=40, height=15):
        self.width = width
        self.height = height
        self.map = [[FLOOR for _ in range(width)] for _ in range(height)]
        self.monsters = []
        self.treasures = []
        self.potions = []
        self.exit_pos = None
        self.generate_room()

    def generate_room(self):
        # Create walls
        for x in range(self.width):
            self.map[0][x] = WALL
            self.map[self.height-1][x] = WALL
        for y in range(self.height):
            self.map[y][0] = WALL
            self.map[y][self.width-1] = WALL

        # Add some random walls/obstacles
        for _ in range(random.randint(3, 8)):
            wall_x = random.randint(2, self.width-3)
            wall_y = random.randint(2, self.height-3)
            wall_len = random.randint(2, 5)

            if random.choice([True, False]):
                # Horizontal wall
                for i in range(wall_len):
                    if wall_x + i < self.width - 1:
                        self.map[wall_y][wall_x + i] = WALL
            else:
                # Vertical wall
                for i in range(wall_len):
                    if wall_y + i < self.height - 1:
                        self.map[wall_y + i][wall_x] = WALL

        # Add exit door
        self.exit_pos = (self.width - 2, random.randint(self.height//2 - 2, self.height//2 + 2))

        # Add monsters
        num_monsters = random.randint(2, 4)
        for _ in range(num_monsters):
            self.add_random_item('monster')

        # Add treasure
        num_treasure = random.randint(1, 3)
        for _ in range(num_treasure):
            self.add_random_item('treasure')

        # Add potions
        num_potions = random.randint(0, 2)
        for _ in range(num_potions):
            self.add_random_item('potion')

    def add_random_item(self, item_type):
        max_attempts = 50
        for _ in range(max_attempts):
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

class Game:
    def __init__(self):
        self.player = Player()
        self.current_room = None
        self.room_number = 1
        self.running = True
        self.message = "Welcome to the Dungeon! Find the exit (+) to progress."
        self.combat_mode = False
        self.current_enemy = None

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def new_room(self):
        self.current_room = Room()
        self.player.x = 2
        self.player.y = self.current_room.height // 2
        self.message = f"Entered room {self.room_number}. Find the exit!"

    def draw_screen(self):
        self.clear_screen()

        if self.combat_mode:
            self.draw_combat_screen()
        else:
            self.draw_exploration_screen()

    def draw_exploration_screen(self):
        # Draw the room
        for y in range(self.current_room.height):
            for x in range(self.current_room.width):
                char = self.current_room.map[y][x]
                color = Color.WHITE

                # Check for exit
                if (x, y) == self.current_room.exit_pos:
                    char = DOOR
                    color = Color.CYAN
                # Check for player
                elif x == self.player.x and y == self.player.y:
                    char = PLAYER_SYMBOL
                    color = Color.YELLOW + Color.BOLD
                # Check for monsters
                elif self.current_room.get_monster_at(x, y):
                    char = random.choice(MONSTER_SYMBOLS)
                    color = Color.RED
                # Check for treasure
                elif self.current_room.get_treasure_at(x, y):
                    char = TREASURE
                    color = Color.YELLOW
                # Check for potions
                elif self.current_room.get_potion_at(x, y):
                    char = POTION
                    color = Color.GREEN
                # Color walls and floor
                elif char == WALL:
                    color = Color.BLUE
                elif char == FLOOR:
                    color = Color.WHITE

                print(f"{color}{char}{Color.RESET}", end='')
            print()

        # Draw UI
        print(f"\n{Color.BOLD}{'='*self.current_room.width}{Color.RESET}")
        print(f"{Color.GREEN}HP: {self.player.hp}/{self.player.max_hp}{Color.RESET}  " +
              f"{Color.YELLOW}Level: {self.player.level} (EXP: {self.player.exp}/{self.player.exp_to_level}){Color.RESET}  " +
              f"{Color.YELLOW}Gold: {self.player.gold}{Color.RESET}  " +
              f"{Color.GREEN}Potions: {self.player.potions}{Color.RESET}")
        print(f"{Color.CYAN}Room: {self.room_number}{Color.RESET}  " +
              f"{Color.MAGENTA}ATK: {self.player.attack}{Color.RESET}  " +
              f"{Color.BLUE}DEF: {self.player.defense}{Color.RESET}")
        print(f"{Color.BOLD}{'='*self.current_room.width}{Color.RESET}")
        print(f"\n{self.message}")
        print(f"\n{Color.WHITE}Controls: WASD/Arrows=Move, P=Potion, Q=Quit{Color.RESET}")

    def draw_combat_screen(self):
        # ASCII art for combat
        enemy = self.current_enemy

        print(f"\n{Color.BOLD}{Color.RED}{'='*50}")
        print(f"COMBAT - {enemy.name} appeared!".center(50))
        print(f"{'='*50}{Color.RESET}\n")

        # Draw enemy ASCII art
        if enemy.type == 'G':
            print(f"{Color.RED}")
            print("     ,      ,")
            print("    /(.-\"\"-.)\\")
            print("|\\ \\/      \\/")
            print("| \\/ ___\\/ |")
            print(" \\/  (o o)  |")
            print(" /  ( (T) ) \\")
            print("|   /\\___/\\  |")
            print("\\  |  \\_/  |")
            print(" \\_/       \\_/")
            print(f"{Color.RESET}")
        elif enemy.type == 'O':
            print(f"{Color.RED}")
            print("      ___")
            print("   __/_  `.  .-\"\"\"\"-.")
            print("   \\_,` | \\-'  /   )`-')")
            print("    \"\") `\"`    \\  ((`\"`")
            print("   ___Y  ,    .'7 /|")
            print("  (_,___/...-` (_/_/")
            print(f"{Color.RESET}")
        elif enemy.type == 'D':
            print(f"{Color.RED}")
            print("                 ______________")
            print("            ,===:'.,            `-._")
            print("                 `:.`---.__         `-._")
            print("                   `:.     `--.         `.")
            print("                     \\.        `.         \\.")
            print("             (,,(,    \\.         `.   ____,-`.,")
            print("          (,'     `/   \\.   ,--.___`.'")
            print("      ,  ,'  ,--.  `,   \\.;'         `")
            print("       `{D, {    \\  :    \\;")
            print("         V,,'    /  /    //")
            print("         j;;    /  ,' ,-//.    ,---.      ,")
            print("         \\;'   /  ,' /  _  \\  /  _  \\   ,'/")
            print("               \\   `'  / \\  `'  / \\  `.' /")
            print("                `.___,'   `.__,'   `.__,'")
            print(f"{Color.RESET}")
        else:  # Skeleton
            print(f"{Color.RED}")
            print("        .-.")
            print("       (o.o)")
            print("        |=|")
            print("       __|__")
            print("     //.=|=.\\\\")
            print("    // .=|=. \\\\")
            print("    \\\\ .=|=. //")
            print("     \\\\(_=_)//")
            print("      (:| |:)")
            print("       || ||")
            print("       () ()")
            print("       || ||")
            print("       || ||")
            print(f"{Color.RESET}")

        # Combat stats
        print(f"\n{Color.BOLD}{'='*50}{Color.RESET}")
        hp_bar_enemy = self.create_hp_bar(enemy.hp, enemy.max_hp, 20)
        hp_bar_player = self.create_hp_bar(self.player.hp, self.player.max_hp, 20)

        print(f"{Color.RED}{enemy.name} (Lvl {enemy.level}){Color.RESET}")
        print(f"HP: {hp_bar_enemy} {enemy.hp}/{enemy.max_hp}")
        print(f"ATK: {enemy.attack}")

        print(f"\n{Color.YELLOW}You (Lvl {self.player.level}){Color.RESET}")
        print(f"HP: {hp_bar_player} {self.player.hp}/{self.player.max_hp}")
        print(f"ATK: {self.player.attack}  DEF: {self.player.defense}")

        print(f"\n{Color.BOLD}{'='*50}{Color.RESET}")
        print(f"\n{self.message}")
        print(f"\n{Color.WHITE}[A]ttack  [R]un  Use [P]otion ({self.player.potions} left){Color.RESET}")

    def create_hp_bar(self, current, maximum, length=20):
        filled = int((current / maximum) * length)
        bar = Color.GREEN + '█' * filled + Color.RED + '░' * (length - filled) + Color.RESET
        return bar

    def handle_input(self):
        if self.combat_mode:
            return self.handle_combat_input()
        else:
            return self.handle_movement_input()

    def handle_movement_input(self):
        if os.name == 'nt':
            import msvcrt
            key = msvcrt.getch()
            if key == b'\xe0':  # Arrow key prefix
                key = msvcrt.getch()
                if key == b'H':
                    return 'w'
                elif key == b'P':
                    return 's'
                elif key == b'K':
                    return 'a'
                elif key == b'M':
                    return 'd'
            else:
                return key.decode('utf-8').lower()
        else:
            import tty
            import termios
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                ch = sys.stdin.read(1)
                if ch == '\x1b':  # Arrow key
                    sys.stdin.read(1)
                    arrow = sys.stdin.read(1)
                    if arrow == 'A':
                        return 'w'
                    elif arrow == 'B':
                        return 's'
                    elif arrow == 'D':
                        return 'a'
                    elif arrow == 'C':
                        return 'd'
                return ch.lower()
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def handle_combat_input(self):
        return self.handle_movement_input()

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
            self.message = f"{Color.YELLOW}Found {gold} gold!{Color.RESET}"
            return

        # Check for potions
        potion = self.current_room.get_potion_at(new_x, new_y)
        if potion:
            self.player.potions += 1
            self.current_room.remove_potion(potion)
            self.message = f"{Color.GREEN}Found a health potion!{Color.RESET}"
            return

        # Normal movement
        if self.current_room.is_walkable(new_x, new_y):
            self.player.x = new_x
            self.player.y = new_y
            self.message = ""
        else:
            self.message = "Can't walk through walls!"

    def start_combat(self, monster_pos):
        monster_type = random.choice(MONSTER_SYMBOLS)
        self.current_enemy = Monster(monster_type, self.room_number)
        self.combat_mode = True
        self.message = f"A {self.current_enemy.name} blocks your path!"

    def combat_round(self, action):
        enemy = self.current_enemy

        if action == 'a':  # Attack
            # Player attacks
            damage = random.randint(self.player.attack - 3, self.player.attack + 3)
            enemy.take_damage(damage)
            msg = f"You deal {damage} damage! "

            # Check if enemy died
            if not enemy.is_alive():
                self.player.gain_exp(enemy.exp_reward)
                self.player.gold += enemy.gold_reward
                msg += f"\n{Color.GREEN}Victory! Gained {enemy.exp_reward} EXP and {enemy.gold_reward} gold!{Color.RESET}"

                if self.player.exp == 0:  # Just leveled up
                    msg += f"\n{Color.YELLOW}LEVEL UP! Now level {self.player.level}!{Color.RESET}"

                self.message = msg
                self.combat_mode = False

                # Remove monster from room
                monster_pos = self.current_room.get_monster_at(self.player.x + 1, self.player.y)
                if not monster_pos:
                    monster_pos = self.current_room.get_monster_at(self.player.x - 1, self.player.y)
                if not monster_pos:
                    monster_pos = self.current_room.get_monster_at(self.player.x, self.player.y + 1)
                if not monster_pos:
                    monster_pos = self.current_room.get_monster_at(self.player.x, self.player.y - 1)

                if monster_pos:
                    self.current_room.remove_monster(monster_pos)

                return

            # Enemy attacks back
            enemy_damage = random.randint(enemy.attack - 2, enemy.attack + 2)
            actual_damage = self.player.take_damage(enemy_damage)
            msg += f"\n{enemy.name} deals {actual_damage} damage!"

            # Check if player died
            if self.player.hp <= 0:
                self.message = f"{Color.RED}You have been defeated! Game Over!{Color.RESET}"
                self.running = False
                return

            self.message = msg

        elif action == 'r':  # Run
            if random.random() < 0.5:
                self.message = "You escaped!"
                self.combat_mode = False
            else:
                enemy_damage = random.randint(enemy.attack - 2, enemy.attack + 2)
                actual_damage = self.player.take_damage(enemy_damage)
                self.message = f"Failed to escape! {enemy.name} deals {actual_damage} damage!"

                if self.player.hp <= 0:
                    self.message = f"{Color.RED}You have been defeated! Game Over!{Color.RESET}"
                    self.running = False

        elif action == 'p':  # Potion
            if self.player.potions > 0:
                self.player.potions -= 1
                healed = self.player.heal(50)
                msg = f"Healed {healed} HP! "

                # Enemy still attacks
                enemy_damage = random.randint(enemy.attack - 2, enemy.attack + 2)
                actual_damage = self.player.take_damage(enemy_damage)
                msg += f"\n{enemy.name} deals {actual_damage} damage!"

                if self.player.hp <= 0:
                    self.message = f"{Color.RED}You have been defeated! Game Over!{Color.RESET}"
                    self.running = False
                    return

                self.message = msg
            else:
                self.message = "No potions left!"

    def run(self):
        self.new_room()

        while self.running:
            self.draw_screen()

            key = self.handle_input()

            if key == 'q':
                self.running = False
                break

            if self.combat_mode:
                if key in ['a', 'r', 'p']:
                    self.combat_round(key)
            else:
                if key == 'w':
                    self.move_player(0, -1)
                elif key == 's':
                    self.move_player(0, 1)
                elif key == 'a':
                    self.move_player(-1, 0)
                elif key == 'd':
                    self.move_player(1, 0)
                elif key == 'p':
                    if self.player.potions > 0:
                        self.player.potions -= 1
                        healed = self.player.heal(50)
                        self.message = f"{Color.GREEN}Healed {healed} HP!{Color.RESET}"
                    else:
                        self.message = "No potions left!"

        self.clear_screen()
        print(f"\n{Color.BOLD}{Color.CYAN}{'='*50}")
        print("GAME OVER".center(50))
        print(f"{'='*50}{Color.RESET}\n")
        print(f"Final Stats:")
        print(f"  Level: {self.player.level}")
        print(f"  Gold: {self.player.gold}")
        print(f"  Rooms Cleared: {self.room_number - 1}")
        print(f"\nThanks for playing!\n")

if __name__ == "__main__":
    game = Game()
    game.run()
