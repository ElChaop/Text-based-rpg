import random
import sys
from typing import Dict, List, Optional, Tuple

from models import Player, Enemy, Room, Item  # assuming these are in models.py


class Game:
    def __init__(self) -> None:
        self.rooms: Dict[Tuple[int, int], Room] = {}
        self.random_enemies: List[Enemy] = []
        self.random_encounter_chance: float = 0.30

        # Define world boundaries (can be changed later)
        self.min_x, self.max_x = 0, 2
        self.min_y, self.max_y = 0, 2

    # ----- World setup -----

    def add_room(self, room: Room) -> None:
        self.rooms[(room.x, room.y)] = room

    def room_at(self, x: int, y: int) -> Optional[Room]:
        return self.rooms.get((x, y))

    def spawn_random_enemy_in(self, room: Room) -> Optional[Enemy]:
        if not self.random_enemies:
            return None
        prototype = random.choice(self.random_enemies)
        spawned = Enemy(
            name=prototype.name,
            max_hp=prototype.max_hp,
            attack=prototype.attack,
            defense=prototype.defense,
            description=prototype.description,
            loot_table=prototype.loot_table[:],  # shallow copy
        )
        room.enemy = spawned
        print(f"\nA wild {spawned.name} appears!")
        return spawned

    # ----- Player movement and room entering -----

    def enter_room(self, player: Player) -> None:
        room = self.room_at(player.x, player.y)
        if not room:
            print("There's nothing here. (You are out of bounds.)")
            return
        room.display()

        # Random encounter if no enemy alive
        if not (room.enemy and room.enemy.is_alive()):
            if random.random() < self.random_encounter_chance and self.random_enemies:
                self.spawn_random_enemy_in(room)
                self.start_combat(player, room.enemy, room)

    # ----- Combat -----

    def start_combat(self, player: Player, enemy: Enemy, room: Room) -> None:
        print(f"\n*** Combat: {player.name} vs {enemy.name} ***")
        player.ability_used = False
        enemy.stunned = False

        while player.hp > 0 and enemy.is_alive():
            print("\n" + "-" * 30)
            print("Enemy:", enemy.summary())
            print(f"You   : HP {player.hp}/{player.max_hp}")
            print("-" * 30)
            print("Actions: (1) Attack   (2) Use Item   (3) Run")
            cmd = input("Choose an action [1/2/3]: ").strip()

            if cmd == "1":
                self.handle_player_attack(player, enemy)
            elif cmd == "2":
                player.show_inventory()
                name = input("Type the item name to use (or blank to cancel): ").strip()
                if name:
                    player.use_item(name)
            elif cmd == "3":
                if self.attempt_flee(player, enemy):
                    print("You fled the battle!")
                    return
                else:
                    print("Failed to flee!")
            else:
                print("Invalid choice.")
                continue

            if not enemy.is_alive():
                print(f"\nYou defeated {enemy.name}!")
                self.handle_enemy_death(player, enemy, room)
                return

            # Enemy's turn
            if enemy.stunned:
                print(f"{enemy.name} is stunned and can't act this turn.")
                enemy.stunned = False
            else:
                dmg = self.calculate_enemy_damage(player, enemy)
                player.hp -= dmg
                print(f"{enemy.name} hits you for {dmg} damage. (HP {max(0, player.hp)}/{player.max_hp})")

            if player.hp <= 0:
                print("You have been slain. Game Over.")
                sys.exit(0)

        print("*** Combat ended ***")

    def handle_player_attack(self, player: Player, enemy: Enemy) -> None:
        print("\nAttack options: (1) Normal Attack   (2) Special Ability")
        choice = input("Choose [1/2]: ").strip()
        if choice == "1":
            damage = player.calculate_attack_damage()
            net = max(0, damage - enemy.defense)
            enemy.hp -= net
            print(f"You attack for {damage} -> net {net} after enemy defense. ({max(0, enemy.hp)}/{enemy.max_hp})")
        elif choice == "2":
            if not player.use_ability(enemy):
                print("Ability failed or already used.")
        else:
            print("Invalid attack choice.")

    def calculate_enemy_damage(self, player: Player, enemy: Enemy) -> int:
        armor = player.equipped_armor.value if player.equipped_armor else 0
        damage = max(0, enemy.attack - armor)
        # Chance to dodge based on dexterity
        if player.dexterity > random.randint(1, 20):
            print("You partially dodge the attack!")
            damage = max(0, damage - player.dexterity // 2)
        return damage

    def attempt_flee(self, player: Player, enemy: Enemy) -> bool:
        flee_chance = player.dexterity / 40.0
        return random.random() < flee_chance

    def handle_enemy_death(self, player: Player, enemy: Enemy, room: Room) -> None:
        print(f"{enemy.name} collapses.")
        # Give loot
        if enemy.loot_table:
            for item, chance in enemy.loot_table:
                if random.random() < chance:
                    room.items.append(item)
                    print(f"Enemy dropped: {item.name}")
        room.enemy = None

    # Command input and processing

    def prompt_options(self, player: Player) -> None:
        """Main command prompt. Supports movement and actions."""
        print("\nCommands (W/A/S/D to move):")
        print(" TAKE <item>    DROP <item>    USE <item>")
        print(" EQUIP <item>   UNEQUIP WEAPON/ARMOR")
        print(" EXAMINE <item> COMBAT    I (inventory)   Q (quit)")
        cmd_line = input(">>> ").strip()
        if not cmd_line:
            return

        parts = cmd_line.split(maxsplit=1)
        cmd = parts[0].upper()

        if cmd in ("Q", "QUIT"):
            print("Goodbye.")
            sys.exit(0)

        if cmd in ("I", "INVENTORY"):
            player.show_inventory()
            return

        if cmd == "TAKE" and len(parts) == 2:
            room = self.room_at(player.x, player.y)
            if room:
                player.take_item(room, parts[1])
            else:
                print("There's no room here.")
            return

        if cmd == "DROP" and len(parts) == 2:
            room = self.room_at(player.x, player.y)
            if room:
                player.drop_item(room, parts[1])
            else:
                print("There's no room here.")
            return

        if cmd == "USE" and len(parts) == 2:
            player.use_item(parts[1])
            return

        if cmd == "EQUIP" and len(parts) == 2:
            player.equip_item(parts[1])
            return

        if cmd == "UNEQUIP" and len(parts) == 2:
            player.unequip(parts[1])
            return

        if cmd == "EXAMINE" and len(parts) == 2:
            self.examine_item(player, parts[1])
            return

        if cmd == "COMBAT":
            room = self.room_at(player.x, player.y)
            if room and room.enemy and room.enemy.is_alive():
                self.start_combat(player, room.enemy, room)
            else:
                print("No enemy here to fight.")
            return

        # Movement using WASD
        move_map = {
            "W": (0, 1),
            "A": (-1, 0),
            "S": (0, -1),
            "D": (1, 0)
        }
        if cmd in move_map and len(parts) == 1:
            dx, dy = move_map[cmd]
            new_x, new_y = player.x + dx, player.y + dy
            if self.min_x <= new_x <= self.max_x and self.min_y <= new_y <= self.max_y:
                player.x, player.y = new_x, new_y
            else:
                print("You can't go that way.")
            return

        print("Unknown command. Try again.")

    def examine_item(self, player: Player, name: str) -> None:
        name = name.upper()
        # Check inventory
        for it in player.inventory:
            if it.name.startswith(name):
                print(it.long())
                return
        # Check equipped items
        for eq in (player.equipped_weapon, player.equipped_armor):
            if eq and eq.name.startswith(name):
                print(f"{eq.name} (equipped): {eq.description}")
                return
        # Check room items
        room = self.room_at(player.x, player.y)
        if room:
            for it in room.items:
                if it.name.startswith(name):
                    print(it.long())
                    return
        print("You don't see that item here.")
